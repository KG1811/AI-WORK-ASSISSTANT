from abc import ABC, abstractmethod
from typing import Any, Dict, List


class EmailProviderBase(ABC):
    provider_name: str

    @abstractmethod
    def get_auth_url(self) -> str:
        pass

    @abstractmethod
    def fetch_emails(self, query: str = "", max_results: int = 20) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def create_draft(self, to: str, subject: str, body: str) -> Dict[str, Any]:
        pass


class MeetingProviderBase(ABC):
    provider_name: str

    @abstractmethod
    def fetch_meetings(self) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def fetch_transcript(self, meeting_external_id: str) -> Dict[str, Any]:
        pass
