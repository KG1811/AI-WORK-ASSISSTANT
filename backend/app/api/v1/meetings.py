from pathlib import Path
from typing import List
import uuid
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.core.database import get_db
from app.models.models import Meeting, MeetingParticipant, Transcript, User
from app.schemas.schemas import MeetingCreate, MeetingOut, MeetingUpdateSummary
from app.services.ai.graphs import run_meeting_workflow
from app.services.approval_service import create_approval_request, log_audit
from app.services.transcription_service import transcribe_audio_file

router = APIRouter(prefix="/meetings", tags=["Meetings"])


@router.get("", response_model=List[MeetingOut])
def list_meetings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(Meeting)
        .filter(Meeting.user_id == current_user.id)
        .order_by(Meeting.scheduled_at.desc())
        .all()
    )


@router.post("", response_model=MeetingOut, status_code=status.HTTP_201_CREATED)
def create_meeting(
    payload: MeetingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    meeting = Meeting(
        user_id=current_user.id,
        title=payload.title,
        provider=payload.provider,
        duration_minutes=payload.duration_minutes,
        status="completed" if payload.transcript_text else "scheduled",
    )
    if payload.scheduled_at:
        meeting.scheduled_at = payload.scheduled_at
    db.add(meeting)
    db.flush()

    for name in payload.participants:
        db.add(MeetingParticipant(meeting_id=meeting.id, name=name))

    if payload.transcript_text:
        db.add(Transcript(meeting_id=meeting.id, content=payload.transcript_text, source="manual"))

    log_audit(db, current_user.id, "meeting_created", "meeting", meeting.id, {"title": meeting.title})
    db.commit()
    db.refresh(meeting)
    return meeting


@router.post("/{meeting_id}/upload-audio", response_model=MeetingOut)
async def upload_meeting_audio(
    meeting_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id, Meeting.user_id == current_user.id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    settings = get_settings()
    upload_dir = Path(settings.STORAGE_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)
    dest = upload_dir / f"{uuid.uuid4().hex}_{file.filename}"
    content = await file.read()
    dest.write_bytes(content)

    text, source = transcribe_audio_file(str(dest))
    if meeting.transcript:
        meeting.transcript.content = text
        meeting.transcript.source = source
        meeting.transcript.audio_path = str(dest)
    else:
        db.add(Transcript(meeting_id=meeting.id, content=text, source=source, audio_path=str(dest)))

    db.commit()
    db.refresh(meeting)
    return meeting


@router.post("/{meeting_id}/process", response_model=MeetingOut)
def process_meeting_transcript(
    meeting_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id, Meeting.user_id == current_user.id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    if not meeting.transcript or not meeting.transcript.content.strip():
        raise HTTPException(status_code=400, detail="No transcript available to process")

    res = run_meeting_workflow(meeting.title, meeting.transcript.content)
    meeting.ai_summary = res["summary"]
    meeting.key_points = res["key_points"]
    meeting.decisions = res["decisions"]
    meeting.action_items = res["action_items"]
    meeting.deadlines = res["deadlines"]
    meeting.suggested_followups = res["suggested_followups"]
    meeting.status = "completed"

    for idx, item in enumerate(res["action_items"]):
        create_approval_request(
            db=db,
            user_id=current_user.id,
            action_type="meeting_action",
            title=f"Meeting action: {item}",
            description=f"From meeting '{meeting.title}'",
            payload={"title": item, "source_type": "meeting", "source_id": meeting.id},
            idempotency_key=f"meeting-{meeting.id}-action-{idx}",
        )

    for idx, fu in enumerate(res["suggested_followups"]):
        create_approval_request(
            db=db,
            user_id=current_user.id,
            action_type="create_followup",
            title=f"Follow-up: {fu}",
            description=f"From meeting '{meeting.title}'",
            payload={"title": fu, "source_type": "meeting", "source_id": meeting.id},
            idempotency_key=f"meeting-{meeting.id}-followup-{idx}",
        )

    log_audit(db, current_user.id, "meeting_processed", "meeting", meeting.id, {"is_mock_ai": res.get("is_mock_ai", True)})
    db.commit()
    db.refresh(meeting)
    return meeting


@router.patch("/{meeting_id}/summary", response_model=MeetingOut)
def update_meeting_summary(
    meeting_id: int,
    payload: MeetingUpdateSummary,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id, Meeting.user_id == current_user.id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(meeting, field, value)
    db.commit()
    db.refresh(meeting)
    return meeting
