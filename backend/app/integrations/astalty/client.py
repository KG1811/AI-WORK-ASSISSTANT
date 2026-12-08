from typing import Any, Dict, Optional
import httpx

from app.integrations.astalty.base import AstaltyProviderBase
from app.integrations.astalty.exceptions import AstaltyAPIError, AstaltyNotConfiguredError
from app.integrations.astalty.schemas import (
    AstaltyDocumentPayload,
    AstaltyNotePayload,
    AstaltySyncResult,
    AstaltyTaskPayload,
)


class LiveAstaltyClient(AstaltyProviderBase):
    """
    Real Astalty API adapter structure.
    Requires verified ASTALTY_API_KEY and ASTALTY_BASE_URL from client.
    Does not invent endpoints or response formats; raises AstaltyNotConfiguredError when credentials are absent.
    """

    def __init__(self, api_key: Optional[str], base_url: Optional[str], timeout: float = 15.0):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/") if base_url else None
        self.timeout = timeout

    def _ensure_configured(self):
        if not self.api_key or not self.base_url:
            raise AstaltyNotConfiguredError(
                "Astalty live credentials (ASTALTY_API_KEY, ASTALTY_BASE_URL) are not configured."
            )

    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    def health_check(self) -> Dict[str, Any]:
        if not self.api_key or not self.base_url:
            return {
                "connected": False,
                "mode": "live",
                "is_simulated": False,
                "message": "Not Connected: Missing Astalty API key or base URL.",
            }
        try:
            with httpx.Client(timeout=self.timeout) as client:
                resp = client.get(f"{self.base_url}/health", headers=self._headers())
                return {
                    "connected": resp.status_code < 400,
                    "mode": "live",
                    "is_simulated": False,
                    "status_code": resp.status_code,
                    "message": "Connected to Astalty API" if resp.status_code < 400 else f"HTTP {resp.status_code}",
                }
        except Exception as exc:
            return {
                "connected": False,
                "mode": "live",
                "is_simulated": False,
                "message": f"Connection failed: {exc}",
            }

    def sync_task(self, payload: AstaltyTaskPayload) -> AstaltySyncResult:
        self._ensure_configured()
        raise AstaltyAPIError(
            "Live Astalty task endpoint requires verified client API documentation."
        )

    def sync_note(self, payload: AstaltyNotePayload) -> AstaltySyncResult:
        self._ensure_configured()
        raise AstaltyAPIError(
            "Live Astalty note endpoint requires verified client API documentation."
        )

    def sync_document(self, payload: AstaltyDocumentPayload) -> AstaltySyncResult:
        self._ensure_configured()
        raise AstaltyAPIError(
            "Live Astalty document endpoint requires verified client API documentation."
        )
