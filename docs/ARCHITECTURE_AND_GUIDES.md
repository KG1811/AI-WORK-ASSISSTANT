# Architecture, Integrations, Astalty & Deployment Guide

## 1. Architecture Overview
- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS, Lucide Icons (`frontend/src/`).
- **Backend**: FastAPI (`/api/v1/`), Pydantic v2, SQLAlchemy 2.0, Alembic (`backend/app/`).
- **AI Workflows**: LangGraph state graphs (`backend/app/services/ai/graphs.py`) with centralized OpenAI structured outputs (`backend/app/services/ai/llm.py`) and clearly labeled `[MOCK/DEMO AI]` fallbacks when `OPENAI_API_KEY` is not set.
- **Security**: Bcrypt password hashing, JWT bearer auth, Fernet-encrypted integration credentials, user-level data isolation, backend approval enforcement, and idempotency keys.

## 2. Astalty Configuration Guide
Astalty is an **optional** external connector located in `backend/app/integrations/astalty/`.
- **Mock Mode (Default)**: `ASTALTY_ENABLED=false`, `ASTALTY_MODE=mock`. Simulated syncs generate `mock-ast-*` IDs and mark `is_simulated=true`.
- **Live Mode**: Set `ASTALTY_ENABLED=true`, `ASTALTY_MODE=live`, `ASTALTY_API_KEY`, and `ASTALTY_BASE_URL` in `.env` or via the Integrations UI.
- **Note**: Live Astalty endpoints require verified client API documentation; without credentials, live sync raises `AstaltyNotConfiguredError` and preserves all local data.

## 3. External Integrations & OAuth Scopes
- **Gmail**: Requires `GMAIL_CLIENT_ID`, `GMAIL_CLIENT_SECRET` (`gmail.readonly`, `gmail.compose`).
- **Outlook / Teams**: Requires `MS_CLIENT_ID`, `MS_CLIENT_SECRET`, `MS_TENANT_ID` (`Mail.Read`, `Mail.ReadWrite`, `OnlineMeetings.Read`).
- **Google Meet**: Requires `GOOGLE_MEET_CLIENT_ID`, `GOOGLE_MEET_CLIENT_SECRET`.
- **Zoom**: Requires `ZOOM_CLIENT_ID`, `ZOOM_CLIENT_SECRET` (`meeting:read`, `recording:read`).
All providers gracefully operate in Mock/Manual fallback mode when credentials are absent.

## 4. Known Limitations
- Live OAuth token exchange callbacks and live Astalty HTTP endpoints require client-provided credentials and verified API documentation.
- OCR fallback requires the `tesseract-ocr` system binary (included in `backend/Dockerfile`).
