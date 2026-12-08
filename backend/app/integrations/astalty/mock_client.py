import uuid
from typing import Any, Dict

from app.integrations.astalty.base import AstaltyProviderBase
from app.integrations.astalty.schemas import (
    AstaltyDocumentPayload,
    AstaltyNotePayload,
    AstaltySyncResult,
    AstaltyTaskPayload,
)


class MockAstaltyClient(AstaltyProviderBase):
    """Working mock Astalty provider for demonstration when API credentials are unavailable."""

    def health_check(self) -> Dict[str, Any]:
        return {
            "connected": True,
            "mode": "mock",
            "is_simulated": True,
            "message": "Astalty Mock Mode active. Simulated records are clearly marked.",
        }

    def sync_task(self, payload: AstaltyTaskPayload) -> AstaltySyncResult:
        ext_id = f"mock-ast-task-{payload.local_id}-{uuid.uuid4().hex[:6]}"
        return AstaltySyncResult(
            success=True,
            external_id=ext_id,
            mode="mock",
            is_simulated=True,
            message=f"[SIMULATED] Task '{payload.title}' synced to Mock Astalty.",
        )

    def sync_note(self, payload: AstaltyNotePayload) -> AstaltySyncResult:
        ext_id = f"mock-ast-note-{payload.local_id}-{uuid.uuid4().hex[:6]}"
        return AstaltySyncResult(
            success=True,
            external_id=ext_id,
            mode="mock",
            is_simulated=True,
            message=f"[SIMULATED] Note '{payload.title}' synced to Mock Astalty.",
        )

    def sync_document(self, payload: AstaltyDocumentPayload) -> AstaltySyncResult:
        ext_id = f"mock-ast-doc-{payload.local_id}-{uuid.uuid4().hex[:6]}"
        return AstaltySyncResult(
            success=True,
            external_id=ext_id,
            mode="mock",
            is_simulated=True,
            message=f"[SIMULATED] Document '{payload.filename}' synced to Mock Astalty.",
        )
