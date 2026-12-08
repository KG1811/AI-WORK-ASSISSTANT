from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.models import (
    Approval,
    AuditLog,
    Document,
    Email,
    FollowUp,
    Meeting,
    Task,
    User,
)

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/metrics")
def get_dashboard_metrics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    uid = current_user.id
    now = datetime.now(timezone.utc)

    emails_total = db.query(Email).filter(Email.user_id == uid).count()
    emails_processed = db.query(Email).filter(Email.user_id == uid, Email.is_processed == True).count()
    emails_important = db.query(Email).filter(Email.user_id == uid, Email.is_important == True).count()

    tasks_pending = db.query(Task).filter(Task.user_id == uid, Task.status == "pending").count()
    tasks_completed = db.query(Task).filter(Task.user_id == uid, Task.status == "completed").count()
    tasks_overdue = (
        db.query(Task)
        .filter(Task.user_id == uid, Task.status != "completed", Task.due_date != None, Task.due_date < now)
        .count()
    )

    upcoming_meetings = db.query(Meeting).filter(Meeting.user_id == uid).count()
    pending_approvals = db.query(Approval).filter(Approval.user_id == uid, Approval.status == "pending").count()
    uploaded_documents = db.query(Document).filter(Document.user_id == uid).count()
    upcoming_followups = db.query(FollowUp).filter(FollowUp.user_id == uid, FollowUp.status == "pending").count()

    recent_activity = (
        db.query(AuditLog)
        .filter(AuditLog.user_id == uid)
        .order_by(AuditLog.created_at.desc())
        .limit(8)
        .all()
    )

    return {
        "emails_total": emails_total,
        "emails_processed": emails_processed,
        "emails_important": emails_important,
        "tasks_pending": tasks_pending,
        "tasks_completed": tasks_completed,
        "tasks_overdue": tasks_overdue,
        "upcoming_meetings": upcoming_meetings,
        "pending_approvals": pending_approvals,
        "uploaded_documents": uploaded_documents,
        "upcoming_followups": upcoming_followups,
        "recent_activity": [
            {
                "id": a.id,
                "action": a.action,
                "entity_type": a.entity_type,
                "created_at": a.created_at,
                "details": a.details,
            }
            for a in recent_activity
        ],
    }
