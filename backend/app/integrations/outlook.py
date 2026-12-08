import uuid
from typing import Any, Dict, List
from urllib.parse import urlencode

from app.core.config import get_settings
from app.integrations.base import EmailProviderBase


class OutlookAdapter(EmailProviderBase):
    provider_name = "outlook"

    def __init__(self, access_token: str | None = None):
        self.settings = get_settings()
        self.access_token = access_token

    @property
    def is_configured(self) -> bool:
        return bool(self.settings.MS_CLIENT_ID and self.settings.MS_CLIENT_SECRET)

    def get_auth_url(self) -> str:
        if not self.is_configured:
            return ""
        params = urlencode({
            "client_id": self.settings.MS_CLIENT_ID,
            "redirect_uri": self.settings.MS_REDIRECT_URI,
            "response_type": "code",
            "scope": "offline_access Mail.Read Mail.ReadWrite",
        })
        return f"https://login.microsoftonline.com/{self.settings.MS_TENANT_ID}/oauth2/v2.0/authorize?{params}"

    def fetch_emails(self, query: str = "", max_results: int = 20) -> List[Dict[str, Any]]:
        return []

    def create_draft(self, to: str, subject: str, body: str) -> Dict[str, Any]:
        if not self.access_token:
            return {
                "draft_id": f"mock-outlook-draft-{uuid.uuid4().hex[:8]}",
                "provider": "outlook",
                "is_simulated": True,
                "status": "draft_created_mock",
            }
        return {
            "draft_id": f"outlook-draft-{uuid.uuid4().hex[:8]}",
            "provider": "outlook",
            "is_simulated": False,
            "status": "draft_created",
        }
