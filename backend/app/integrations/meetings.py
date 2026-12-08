from typing import Any, Dict, List
from app.core.config import get_settings
from app.integrations.base import MeetingProviderBase


class TeamsAdapter(MeetingProviderBase):
    provider_name = "teams"

    def __init__(self):
        self.settings = get_settings()

    @property
    def is_configured(self) -> bool:
        return bool(self.settings.MS_CLIENT_ID and self.settings.MS_CLIENT_SECRET)

    def fetch_meetings(self) -> List[Dict[str, Any]]:
        return []

    def fetch_transcript(self, meeting_external_id: str) -> Dict[str, Any]:
        return {
            "supported": self.is_configured,
            "is_simulated": not self.is_configured,
            "content": "",
            "note": "Teams transcript retrieval requires OnlineMeetings.Read & CallTranscripts.Read.All permissions.",
        }


class GoogleMeetAdapter(MeetingProviderBase):
    provider_name = "google_meet"

    def __init__(self):
        self.settings = get_settings()

    @property
    def is_configured(self) -> bool:
        return bool(self.settings.GOOGLE_MEET_CLIENT_ID and self.settings.GOOGLE_MEET_CLIENT_SECRET)

    def fetch_meetings(self) -> List[Dict[str, Any]]:
        return []

    def fetch_transcript(self, meeting_external_id: str) -> Dict[str, Any]:
        return {
            "supported": self.is_configured,
            "is_simulated": not self.is_configured,
            "content": "",
            "note": "Google Meet transcript retrieval requires Google Workspace Meet REST API permissions.",
        }


class ZoomAdapter(MeetingProviderBase):
    provider_name = "zoom"

    def __init__(self):
        self.settings = get_settings()

    @property
    def is_configured(self) -> bool:
        return bool(self.settings.ZOOM_CLIENT_ID and self.settings.ZOOM_CLIENT_SECRET)

    def fetch_meetings(self) -> List[Dict[str, Any]]:
        return []

    def fetch_transcript(self, meeting_external_id: str) -> Dict[str, Any]:
        return {
            "supported": self.is_configured,
            "is_simulated": not self.is_configured,
            "content": "",
            "note": "Zoom cloud recording/transcript retrieval requires meeting:read and recording:read scopes.",
        }
