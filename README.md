# AI Work Assistant

A production-oriented, human-in-the-loop AI-powered executive work assistant built with **React + TypeScript + Tailwind CSS**, **FastAPI + SQLAlchemy + PostgreSQL/Alembic**, **LangGraph + OpenAI**, **PyMuPDF + OCR**, and modular integration adapters for **Gmail, Outlook, Teams, Google Meet, Zoom, and Astalty**.

## Features

- **Dashboard**: Real-time database-driven metrics across emails, tasks, meetings, documents, follow-ups, approvals, and audit logs.
- **Email Assistant**: Gmail & Outlook adapters, LangGraph summarization, importance detection, action-item extraction, and human-approved draft creation (never auto-sends).
- **Task Management**: Full CRUD, priorities, status tracking, AI-extracted tasks (approval-gated), and optional Astalty sync.
- **Notes**: Create, edit, pin, categorize, and AI-summarize notes.
- **Meeting Assistant**: Teams, Google Meet, Zoom adapters + manual transcript & audio upload (Whisper API / mock fallback) with LangGraph summarization.
- **Document Intelligence**: PDF upload, PyMuPDF text extraction + Tesseract OCR fallback, AI summaries, and grounded Q&A with page references.
- **Follow-ups**: Track reminders and follow-ups linked to source records.
- **Approval Center (Mandatory)**: Backend-enforced human-in-the-loop approval with `pending`, `approved`, `rejected`, `executing`, `completed`, and `failed` states, idempotency keys, and audit logs.
- **Astalty Integration**: Independent local PostgreSQL operation with a working Mock Astalty provider and Live Astalty adapter structure.

## Demo Credentials

- **Email**: `demo@aiworkassistant.com`
- **Password**: `DemoPass123!`
- Or click **One-Click Demo Workspace Login** on the login screen.

## Quick Start (Local)

### 1. Backend
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
Swagger API docs: `http://localhost:8000/docs`

### 2. Frontend
```powershell
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`

### 3. Docker Compose (PostgreSQL + Backend + Frontend)
```powershell
docker-compose up --build
```

## Running Tests
```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```
