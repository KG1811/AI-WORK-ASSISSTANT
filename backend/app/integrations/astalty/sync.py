from datetime import datetime, timezone
from typing import Optional
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import decrypt_secret
from app.integrations.astalty.base import AstaltyProviderBase
from app.integrations.astalty.client import LiveAstaltyClient
from app.integrations.astalty.documents import sync_document_to_astalty
from app.integrations.astalty.exceptions import AstaltyDuplicateSyncError, AstaltyError
from app.integrations.astalty.mock_client import MockAstaltyClient
from app.integrations.astalty.notes import sync_note_to_astalty
from app.integrations.astalty.tasks import sync_task_to_astalty
from app.models.models import Document, IntegrationConfig, Note, SyncJob, Task


def get_astalty_provider(db: Session, user_id: int) -> tuple[AstaltyProviderBase, str]:
    settings = get_settings()
    config = (
        db.query(IntegrationConfig)
        .filter(IntegrationConfig.user_id == user_id, IntegrationConfig.provider == "astalty")
        .first()
    )
    mode = config.mode if config else settings.ASTALTY_MODE
    if mode == "live":
        api_key = decrypt_secret(config.encrypted_api_key) if (config and config.encrypted_api_key) else settings.ASTALTY_API_KEY
        base_url = (config.base_url if config and config.base_url else settings.ASTALTY_BASE_URL)
        return LiveAstaltyClient(api_key=api_key, base_url=base_url), "live"
    return MockAstaltyClient(), "mock"


def execute_astalty_sync(
    db: Session,
    user_id: int,
    entity_type: str,
    entity_id: int,
    idempotency_key: Optional[str] = None,
) -> SyncJob:
    key = idempotency_key or f"astalty-{user_id}-{entity_type}-{entity_id}"
    existing = db.query(SyncJob).filter(SyncJob.idempotency_key == key).first()
    if existing and existing.status == "completed":
        raise AstaltyDuplicateSyncError(
            f"Duplicate sync prevented for {entity_type} #{entity_id} (already synced)."
        )

    provider, mode = get_astalty_provider(db, user_id)
    job = existing or SyncJob(
        user_id=user_id,
        provider="astalty",
        mode=mode,
        entity_type=entity_type,
        entity_id=entity_id,
        idempotency_key=key,
        status="pending",
        is_simulated=(mode == "mock"),
    )
    if not existing:
        db.add(job)
        db.flush()

    try:
        if entity_type == "task":
            entity = db.query(Task).filter(Task.id == entity_id, Task.user_id == user_id).first()
            if not entity:
                raise AstaltyError(f"Task #{entity_id} not found.")
            res = sync_task_to_astalty(provider, entity)
            entity.astalty_external_id = res.external_id
        elif entity_type == "note":
            entity = db.query(Note).filter(Note.id == entity_id, Note.user_id == user_id).first()
            if not entity:
                raise AstaltyError(f"Note #{entity_id} not found.")
            res = sync_note_to_astalty(provider, entity)
            entity.astalty_external_id = res.external_id
        elif entity_type == "document":
            entity = db.query(Document).filter(Document.id == entity_id, Document.user_id == user_id).first()
            if not entity:
                raise AstaltyError(f"Document #{entity_id} not found.")
            res = sync_document_to_astalty(provider, entity)
            entity.astalty_external_id = res.external_id
        else:
            raise AstaltyError(f"Unsupported entity type: {entity_type}")

        job.status = "completed"
        job.external_id = res.external_id
        job.is_simulated = res.is_simulated
        job.completed_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(job)
        return job
    except Exception as exc:
        # Preserve local data on sync failure
        job.status = "failed"
        job.error_message = str(exc)
        db.commit()
        db.refresh(job)
        raise
