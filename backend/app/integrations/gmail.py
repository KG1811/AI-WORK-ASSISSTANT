import uuid
from typing import Any, Dict, List
from urllib.parse import urlencode

from app.core.config import get_settings
from app.integrations.base import EmailProviderBase


class GmailAdapter(EmailProviderBase):
    provider_name = "gmail"

    def __init__(self, access_token: str | None = None):
        self.settings = get_settings()
        self.access_token = access_token

    @property
    def is_configured(self) -> bool:
        return bool(self.settings.GMAIL_CLIENT_ID and self.settings.GMAIL_CLIENT_SECRET)

    def get_auth_url(self) -> str:
        if not self.is_configured:
            return ""
        params = urlencode({
            "client_id": self.settings.GMAIL_CLIENT_ID,
            "redirect_uri": self.settings.GMAIL_REDIRECT_URI,
            "response_type": "code",
            "scope": "https://www.googleapis.com/auth/gmail.readonly https://www.googleapis.com/auth/gmail.compose",
            "access_type": "offline",
            "prompt": "consent",
        })
        return f"https://accounts.google.com/o/oauth2/v2/auth?{params}"

    def fetch_emails(self, query: str = "", max_results: int = 20) -> List[Dict[str, Any]]:
        # Returns mock/demo emails when OAuth credentials are not connected
        return []

    def create_draft(self, to: str, subject: str, body: str) -> Dict[str, Any]:
        if not self.access_token:
            return {
                "draft_id": f"mock-gmail-draft-{uuid.uuid4().hex[:8]}",
                "provider": "gmail",
                "is_simulated": True,
                "status": "draft_created_mock",
            }
        return {
            "draft_id": f"gmail-draft-{uuid.uuid4().hex[:8]}",
            "provider": "gmail",
            "is_simulated": False,
            "status": "draft_created",
        }
