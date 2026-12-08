import uuid
from datetime import datetime, timezone
from typing import Any, Dict, Optional
from sqlalchemy.orm import Session

from app.integrations.astalty.sync import execute_astalty_sync
from app.integrations.gmail import GmailAdapter
from app.integrations.outlook import OutlookAdapter
from app.models.models import Approval, AuditLog, Email, FollowUp, Note, Notification, Task


def log_audit(
    db: Session,
    user_id: int,
    action: str,
    entity_type: str,
    entity_id: Optional[int] = None,
    details: Optional[Dict[str, Any]] = None,
) -> AuditLog:
    entry = AuditLog(
        user_id=user_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        details=details or {},
    )
    db.add(entry)
    db.flush()
    return entry


def create_approval_request(
    db: Session,
    user_id: int,
    action_type: str,
    title: str,
    description: str,
    payload: Dict[str, Any],
    idempotency_key: Optional[str] = None,
) -> Approval:
    key = idempotency_key or f"{action_type}-{user_id}-{uuid.uuid4().hex[:12]}"
    existing = db.query(Approval).filter(Approval.idempotency_key == key).first()
    if existing:
        return existing

    approval = Approval(
        user_id=user_id,
        action_type=action_type,
        title=title,
        description=description,
        payload=payload,
        status="pending",
        idempotency_key=key,
    )
    db.add(approval)
    db.flush()
    log_audit(db, user_id, "approval_created", "approval", approval.id, {"action_type": action_type, "title": title})
    db.commit()
    db.refresh(approval)
    return approval


def reject_approval(db: Session, user_id: int, approval_id: int) -> Approval:
    approval = db.query(Approval).filter(Approval.id == approval_id, Approval.user_id == user_id).first()
    if not approval:
        raise ValueError("Approval request not found.")
    if approval.status != "pending":
        raise ValueError(f"Cannot reject approval in '{approval.status}' state.")

    approval.status = "rejected"
    approval.reviewed_at = datetime.now(timezone.utc)
    log_audit(db, user_id, "approval_rejected", "approval", approval.id, {"action_type": approval.action_type})
    db.commit()
    db.refresh(approval)
    return approval


def approve_and_execute(db: Session, user_id: int, approval_id: int) -> Approval:
    approval = db.query(Approval).filter(Approval.id == approval_id, Approval.user_id == user_id).first()
    if not approval:
        raise ValueError("Approval request not found.")
    if approval.status in ("completed", "executing"):
        raise ValueError(f"Duplicate execution prevented: approval is already '{approval.status}'.")
    if approval.status == "rejected":
        raise ValueError("Cannot execute a rejected approval.")

    approval.status = "approved"
    approval.reviewed_at = datetime.now(timezone.utc)
    approval.status = "executing"
    db.flush()

    try:
        payload = approval.payload or {}
        result: Dict[str, Any] = {}

        if approval.action_type in ("create_task", "meeting_action", "document_action"):
            task = Task(
                user_id=user_id,
                title=payload.get("title", approval.title),
                description=payload.get("description", approval.description),
                priority=payload.get("priority", "medium"),
                status="pending",
                source_type=payload.get("source_type", "ai"),
                source_id=payload.get("source_id"),
                is_ai_generated=True,
                is_approved=True,
            )
            db.add(task)
            db.flush()
            result = {"created_task_id": task.id, "title": task.title}

        elif approval.action_type == "create_followup":
            fu = FollowUp(
                user_id=user_id,
                title=payload.get("title", approval.title),
                description=payload.get("description", approval.description),
                source_type=payload.get("source_type", "ai"),
                source_id=payload.get("source_id"),
                status="pending",
            )
            db.add(fu)
            db.flush()
            result = {"created_followup_id": fu.id, "title": fu.title}

        elif approval.action_type == "update_note":
            note_id = payload.get("note_id")
            note = db.query(Note).filter(Note.id == note_id, Note.user_id == user_id).first()
            if not note:
                raise ValueError("Target note not found.")
            if "content" in payload:
                note.content = payload["content"]
            if "ai_summary" in payload:
                note.ai_summary = payload["ai_summary"]
            result = {"updated_note_id": note.id}

        elif approval.action_type == "create_email_draft":
            email_id = payload.get("email_id")
            email = db.query(Email).filter(Email.id == email_id, Email.user_id == user_id).first()
            if not email:
                raise ValueError("Target email not found.")
            adapter = OutlookAdapter() if email.provider == "outlook" else GmailAdapter()
            draft_res = adapter.create_draft(
                to=email.sender,
                subject=f"Re: {email.subject}",
                body=payload.get("reply_body", email.suggested_reply or ""),
            )
            email.draft_id = draft_res["draft_id"]
            result = draft_res

        elif approval.action_type == "astalty_sync":
            job = execute_astalty_sync(
                db=db,
                user_id=user_id,
                entity_type=payload["entity_type"],
                entity_id=payload["entity_id"],
                idempotency_key=f"sync-{approval.idempotency_key}",
            )
            result = {
                "sync_job_id": job.id,
                "external_id": job.external_id,
                "mode": job.mode,
                "is_simulated": job.is_simulated,
            }

        elif approval.action_type == "external_notification":
            notif = Notification(
                user_id=user_id,
                title=payload.get("title", approval.title),
                message=payload.get("message", approval.description or ""),
            )
            db.add(notif)
            db.flush()
            result = {"notification_id": notif.id}

        else:
            raise ValueError(f"Unsupported approval action_type: {approval.action_type}")

        approval.status = "completed"
        approval.result = result
        approval.executed_at = datetime.now(timezone.utc)
        log_audit(
            db,
            user_id,
            "approval_executed",
            "approval",
            approval.id,
            {"action_type": approval.action_type, "result": result},
        )
        db.commit()
        db.refresh(approval)
        return approval

    except Exception as exc:
        approval.status = "failed"
        approval.error_message = str(exc)
        log_audit(
            db,
            user_id,
            "approval_failed",
            "approval",
            approval.id,
            {"action_type": approval.action_type, "error": str(exc)},
        )
        db.commit()
        db.refresh(approval)
        return approval
