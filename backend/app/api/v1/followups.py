from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.models import FollowUp, User
from app.schemas.schemas import FollowUpCreate, FollowUpOut
from app.services.approval_service import log_audit

router = APIRouter(prefix="/followups", tags=["Follow-ups"])


@router.get("", response_model=List[FollowUpOut])
def list_followups(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(FollowUp)
        .filter(FollowUp.user_id == current_user.id)
        .order_by(FollowUp.created_at.desc())
        .all()
    )


@router.post("", response_model=FollowUpOut, status_code=status.HTTP_201_CREATED)
def create_followup(
    payload: FollowUpCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    fu = FollowUp(user_id=current_user.id, **payload.model_dump())
    db.add(fu)
    db.flush()
    log_audit(db, current_user.id, "followup_created", "followup", fu.id, {"title": fu.title})
    db.commit()
    db.refresh(fu)
    return fu


@router.patch("/{followup_id}/complete", response_model=FollowUpOut)
def complete_followup(
    followup_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    fu = db.query(FollowUp).filter(FollowUp.id == followup_id, FollowUp.user_id == current_user.id).first()
    if not fu:
        raise HTTPException(status_code=404, detail="Follow-up not found")
    fu.status = "completed"
    db.commit()
    db.refresh(fu)
    return fu
