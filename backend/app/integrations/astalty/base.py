from abc import ABC, abstractmethod
from typing import Dict, Any

from app.integrations.astalty.schemas import (
    AstaltyDocumentPayload,
    AstaltyNotePayload,
    AstaltySyncResult,
    AstaltyTaskPayload,
)


class AstaltyProviderBase(ABC):
    """Common interface for local, mock, and live Astalty providers."""

    @abstractmethod
    def health_check(self) -> Dict[str, Any]:
        pass

    @abstractmethod
    def sync_task(self, payload: AstaltyTaskPayload) -> AstaltySyncResult:
        pass

    @abstractmethod
    def sync_note(self, payload: AstaltyNotePayload) -> AstaltySyncResult:
        pass

    @abstractmethod
    def sync_document(self, payload: AstaltyDocumentPayload) -> AstaltySyncResult:
        pass
