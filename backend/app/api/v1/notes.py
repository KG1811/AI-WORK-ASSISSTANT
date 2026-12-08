from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.models import Note, User
from app.schemas.schemas import NoteCreate, NoteOut, NoteUpdate
from app.services.ai.graphs import run_note_workflow
from app.services.approval_service import log_audit

router = APIRouter(prefix="/notes", tags=["Notes"])


@router.get("", response_model=List[NoteOut])
def list_notes(
    search: Optional[str] = None,
    category: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(Note).filter(Note.user_id == current_user.id)
    if category:
        q = q.filter(Note.category == category)
    if search:
        like = f"%{search}%"
        q = q.filter((Note.title.ilike(like)) | (Note.content.ilike(like)))
    return q.order_by(Note.is_pinned.desc(), Note.updated_at.desc()).all()


@router.post("", response_model=NoteOut, status_code=status.HTTP_201_CREATED)
def create_note(
    payload: NoteCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    note = Note(user_id=current_user.id, **payload.model_dump())
    db.add(note)
    db.flush()
    log_audit(db, current_user.id, "note_created", "note", note.id, {"title": note.title})
    db.commit()
    db.refresh(note)
    return note


@router.patch("/{note_id}", response_model=NoteOut)
def update_note(
    note_id: int,
    payload: NoteUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    note = db.query(Note).filter(Note.id == note_id, Note.user_id == current_user.id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(note, field, value)
    db.commit()
    db.refresh(note)
    return note


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    note = db.query(Note).filter(Note.id == note_id, Note.user_id == current_user.id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    db.delete(note)
    db.commit()


@router.post("/{note_id}/summarize", response_model=NoteOut)
def summarize_note(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    note = db.query(Note).filter(Note.id == note_id, Note.user_id == current_user.id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    res = run_note_workflow(note.title, note.content)
    note.ai_summary = res["summary"]
    note.ai_action_items = res["action_items"]
    db.commit()
    db.refresh(note)
    return note
