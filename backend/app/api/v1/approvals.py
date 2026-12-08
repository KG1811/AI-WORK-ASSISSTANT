from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.models import Approval, User
from app.schemas.schemas import ApprovalOut
from app.services.approval_service import approve_and_execute, reject_approval

router = APIRouter(prefix="/approvals", tags=["Approval Center"])


@router.get("", response_model=List[ApprovalOut])
def list_approvals(
    status_filter: Optional[str] = Query(None, alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(Approval).filter(Approval.user_id == current_user.id)
    if status_filter:
        q = q.filter(Approval.status == status_filter)
    return q.order_by(Approval.created_at.desc()).all()


@router.post("/{approval_id}/approve", response_model=ApprovalOut)
def approve_item(
    approval_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return approve_and_execute(db, current_user.id, approval_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/{approval_id}/reject", response_model=ApprovalOut)
def reject_item(
    approval_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return reject_approval(db, current_user.id, approval_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
