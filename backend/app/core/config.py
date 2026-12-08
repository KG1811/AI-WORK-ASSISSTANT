from functools import lru_cache
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "AI Work Assistant"
    APP_ENV: str = "development"
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ENCRYPTION_KEY: Optional[str] = None
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # Database
    DATABASE_URL: str = "sqlite:///./ai_work_assistant.db"

    # AI / LLM
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o-mini"
    LLM_TEMPERATURE: float = 0.2

    # Storage
    STORAGE_DIR: str = str(Path(__file__).resolve().parents[3] / "storage" / "uploads")
    MAX_UPLOAD_SIZE_MB: int = 25

    # Gmail
    GMAIL_CLIENT_ID: Optional[str] = None
    GMAIL_CLIENT_SECRET: Optional[str] = None
    GMAIL_REDIRECT_URI: str = "http://localhost:8000/api/v1/integrations/gmail/callback"

    # Microsoft Graph (Outlook & Teams)
    MS_CLIENT_ID: Optional[str] = None
    MS_CLIENT_SECRET: Optional[str] = None
    MS_TENANT_ID: str = "common"
    MS_REDIRECT_URI: str = "http://localhost:8000/api/v1/integrations/outlook/callback"

    # Google Meet
    GOOGLE_MEET_CLIENT_ID: Optional[str] = None
    GOOGLE_MEET_CLIENT_SECRET: Optional[str] = None

    # Zoom
    ZOOM_CLIENT_ID: Optional[str] = None
    ZOOM_CLIENT_SECRET: Optional[str] = None
    ZOOM_ACCOUNT_ID: Optional[str] = None

    # Astalty
    ASTALTY_ENABLED: bool = False
    ASTALTY_MODE: str = "mock"  # "mock" or "live"
    ASTALTY_API_KEY: Optional[str] = None
    ASTALTY_BASE_URL: Optional[str] = None

    # Data retention
    RETENTION_DAYS: int = 90


@lru_cache
def get_settings() -> Settings:
    return Settings()
