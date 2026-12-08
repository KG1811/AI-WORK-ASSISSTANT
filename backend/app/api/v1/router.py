from fastapi import APIRouter

from app.api.v1 import (
    approvals,
    audit_logs,
    auth,
    dashboard,
    documents,
    emails,
    followups,
    integrations,
    meetings,
    notes,
    settings,
    tasks,
)

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(dashboard.router)
api_router.include_router(emails.router)
api_router.include_router(tasks.router)
api_router.include_router(notes.router)
api_router.include_router(meetings.router)
api_router.include_router(documents.router)
api_router.include_router(followups.router)
api_router.include_router(approvals.router)
api_router.include_router(integrations.router)
api_router.include_router(audit_logs.router)
api_router.include_router(settings.router)
