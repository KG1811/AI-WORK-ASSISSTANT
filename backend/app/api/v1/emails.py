from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.models import Email, User
from app.schemas.schemas import ApprovalOut, EmailDraftRequest, EmailOut
from app.services.ai.graphs import run_email_workflow
from app.services.approval_service import create_approval_request, log_audit

router = APIRouter(prefix="/emails", tags=["Email Assistant"])


@router.get("", response_model=List[EmailOut])
def list_emails(
    provider: Optional[str] = None,
    search: Optional[str] = None,
    important_only: bool = False,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(Email).filter(Email.user_id == current_user.id)
    if provider:
        q = q.filter(Email.provider == provider)
    if important_only:
        q = q.filter(Email.is_important == True)
    if search:
        like = f"%{search}%"
        q = q.filter((Email.subject.ilike(like)) | (Email.sender.ilike(like)) | (Email.body.ilike(like)))
    return q.order_by(Email.received_at.desc()).offset(skip).limit(limit).all()


@router.post("/{email_id}/process", response_model=EmailOut)
def process_email_with_ai(
    email_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    email = db.query(Email).filter(Email.id == email_id, Email.user_id == current_user.id).first()
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")

    result = run_email_workflow(email.sender, email.subject, email.body)
    email.category = result["category"]
    email.priority = result["priority"]
    email.is_important = result["is_important"]
    email.ai_summary = result["summary"]
    email.ai_action_items = result["action_items"]
    email.ai_deadlines = result["deadlines"]
    email.suggested_reply = result["suggested_reply"]
    email.is_processed = True

    # Create pending approval for extracted action items (never auto-activate)
    for idx, item in enumerate(result["action_items"]):
        create_approval_request(
            db=db,
            user_id=current_user.id,
            action_type="create_task",
            title=f"Create task from email: {item}",
            description=f"Extracted from email '{email.subject}' ({email.sender})",
            payload={
                "title": item,
                "description": f"From email: {email.subject}",
                "priority": result["priority"],
                "source_type": "email",
                "source_id": email.id,
            },
            idempotency_key=f"email-{email.id}-task-{idx}",
        )

    log_audit(db, current_user.id, "email_processed", "email", email.id, {"is_mock_ai": result.get("is_mock_ai", True)})
    db.commit()
    db.refresh(email)
    return email


@router.post("/{email_id}/request-draft", response_model=ApprovalOut)
def request_email_draft_approval(
    email_id: int,
    payload: EmailDraftRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    email = db.query(Email).filter(Email.id == email_id, Email.user_id == current_user.id).first()
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")

    return create_approval_request(
        db=db,
        user_id=current_user.id,
        action_type="create_email_draft",
        title=f"Create {email.provider.title()} draft reply to {email.sender}",
        description=f"Subject: Re: {email.subject}",
        payload={"email_id": email.id, "reply_body": payload.reply_body},
    )
