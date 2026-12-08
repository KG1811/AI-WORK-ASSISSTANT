from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.security import encrypt_secret
from app.integrations.astalty.sync import get_astalty_provider
from app.integrations.gmail import GmailAdapter
from app.integrations.outlook import OutlookAdapter
from app.models.models import IntegrationConfig, SyncJob, User

router = APIRouter(prefix="/integrations", tags=["Integrations"])


class AstaltyConfigUpdate(BaseModel):
    mode: str = "mock"  # mock or live
    enabled: bool = True
    base_url: Optional[str] = None
    api_key: Optional[str] = None


@router.get("/status")
def get_integrations_status(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    astalty_provider, astalty_mode = get_astalty_provider(db, current_user.id)
    astalty_health = astalty_provider.health_check()

    gmail = GmailAdapter()
    outlook = OutlookAdapter()

    return {
        "astalty": astalty_health,
        "gmail": {
            "connected": gmail.is_configured,
            "mode": "live" if gmail.is_configured else "mock",
            "auth_url": gmail.get_auth_url(),
            "message": "Connected via OAuth" if gmail.is_configured else "Mock Mode (OAuth credentials not set)",
        },
        "outlook": {
            "connected": outlook.is_configured,
            "mode": "live" if outlook.is_configured else "mock",
            "auth_url": outlook.get_auth_url(),
            "message": "Connected via Microsoft Graph" if outlook.is_configured else "Mock Mode (MS Graph credentials not set)",
        },
        "teams": {"connected": False, "mode": "mock", "message": "Requires OnlineMeetings.Read"},
        "google_meet": {"connected": False, "mode": "mock", "message": "Requires Google Workspace Meet API"},
        "zoom": {"connected": False, "mode": "mock", "message": "Requires Zoom OAuth scopes"},
    }


@router.post("/astalty/config")
def update_astalty_config(
    payload: AstaltyConfigUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if payload.mode not in ("mock", "live"):
        raise HTTPException(status_code=400, detail="Mode must be 'mock' or 'live'")

    config = (
        db.query(IntegrationConfig)
        .filter(IntegrationConfig.user_id == current_user.id, IntegrationConfig.provider == "astalty")
        .first()
    )
    if not config:
        config = IntegrationConfig(user_id=current_user.id, provider="astalty")
        db.add(config)

    config.mode = payload.mode
    config.enabled = payload.enabled
    if payload.base_url is not None:
        config.base_url = payload.base_url
    if payload.api_key:
        config.encrypted_api_key = encrypt_secret(payload.api_key)
    config.status = "mock_active" if payload.mode == "mock" else ("configured" if config.encrypted_api_key else "not_connected")
    db.commit()

    provider, _ = get_astalty_provider(db, current_user.id)
    return provider.health_check()


@router.get("/astalty/sync-history")
def get_astalty_sync_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    jobs = (
        db.query(SyncJob)
        .filter(SyncJob.user_id == current_user.id, SyncJob.provider == "astalty")
        .order_by(SyncJob.created_at.desc())
        .limit(50)
        .all()
    )
    return [
        {
            "id": j.id,
            "entity_type": j.entity_type,
            "entity_id": j.entity_id,
            "external_id": j.external_id,
            "mode": j.mode,
            "status": j.status,
            "is_simulated": j.is_simulated,
            "error_message": j.error_message,
            "created_at": j.created_at,
        }
        for j in jobs
    ]
