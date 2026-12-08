# AI Work Assistant

An AI-powered executive work assistant designed to streamline email management, task tracking, meeting summaries, document intelligence and follow-ups through human-in-the-loop automation.

Built with **React, TypeScript, Tailwind CSS, FastAPI, SQLAlchemy, PostgreSQL, LangGraph and OpenAI**, with a modular architecture for external service integrations.

## Project Demo

- **Demo Video:** https://youtu.be/Hp06K0pHraM
- **GitHub Repository:** https://github.com/KG1811/AI-WORK-ASSISSTANT

## Features

- **Dashboard:** Database-driven metrics across emails, tasks, meetings, documents, follow-ups, approvals and audit logs.
- **Email Assistant:** Email classification, summarisation, importance detection, action-item extraction and human-approved reply drafting, with modular Gmail and Outlook integration adapters.
- **Task Management:** Full CRUD operations, priorities, status tracking, AI-extracted tasks with approval workflows and optional Astalty synchronization.
- **Notes:** Create, edit, pin, categorize and AI-summarize notes.
- **Meeting Assistant:** Modular Teams, Google Meet and Zoom integration adapters, along with manual transcript and audio uploads, transcription and AI-powered meeting summaries.
- **Document Intelligence:** PDF upload, PyMuPDF text extraction, Tesseract OCR fallback, AI summaries and document Q&A with page references.
- **Follow-ups:** Track reminders and follow-ups linked to source records.
- **Approval Center:** Backend-enforced human-in-the-loop approval with `pending`, `approved`, `rejected`, `executing`, `completed` and `failed` states, idempotency keys and audit logs.
- **Astalty Integration:** Independent local operation with a mock provider for demonstration and a live integration adapter structure awaiting API documentation, credentials and configuration.

## Implementation Status

The application currently includes a functional local implementation with demo data and mock providers for external integrations.

Core application modules, AI workflows, document processing and approval mechanisms are implemented.

External integrations such as Gmail, Outlook, Teams, Google Meet, Zoom and Astalty require provider credentials, configuration and live integration testing.

Mock data is intended for demonstration and development purposes and should not be confused with synchronized external account data.

## Technology Stack

**Frontend**
- React
- TypeScript
- Vite
- Tailwind CSS

**Backend**
- Python
- FastAPI
- SQLAlchemy
- PostgreSQL
- Alembic

**AI and Processing**
- LangChain
- LangGraph
- OpenAI API
- PyMuPDF
- Tesseract OCR
- Whisper API / mock transcription fallback

**Integrations**
- Gmail API adapter
- Microsoft Outlook / Graph adapter
- Microsoft Teams adapter
- Google Meet adapter
- Zoom adapter
- Astalty adapter

## Demo Credentials

- **Email:** `demo@aiworkassistant.com`
- **Password:** `DemoPass123!`

Alternatively, use the **One-Click Demo Workspace Login** option on the login screen.

These credentials are intended for the local demonstration environment only.

## Quick Start (Local)

### Prerequisites

- Python 3.10+
- Node.js and npm
- PostgreSQL (if not using Docker)
- Git

### 1. Backend Setup

Open a terminal in the project directory:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install -r requirements.txt
```

Start the backend:

```powershell
python -m uvicorn app.main:app --reload --port 8000
```

Backend API documentation:

http://localhost:8000/docs

### 2. Frontend Setup

Open a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the application:

http://localhost:5173

### 3. Docker Compose

To run the PostgreSQL database, backend and frontend using Docker Compose:

```powershell
docker-compose up --build
```

## External Integrations

Live integration configuration requires the appropriate third-party developer credentials and permissions.

- **Gmail:** Google Cloud project, Gmail API and OAuth 2.0 credentials.
- **Outlook:** Microsoft Graph API and Azure application registration.
- **Teams, Google Meet and Zoom:** Provider-specific API access and permissions.
- **Astalty:** Official API documentation, credentials and access from the client.

The application can run locally in demo mode without external integration credentials.

All API credentials, OAuth secrets and access tokens must be configured securely through backend environment variables or an appropriate secrets store. They must never be committed to the repository or exposed in frontend code.

## Human-in-the-Loop Workflow

Important AI-generated actions are subject to explicit human review and approval.

The approval workflow supports:

- Pending approval
- Approved actions
- Rejected actions
- Execution tracking
- Completion and failure states
- Idempotency protection
- Audit logging

Email sending must remain subject to explicit user authorization. AI-generated replies are not automatically sent.

## Running Tests

Run the backend tests:

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

Build the frontend:

```powershell
cd frontend
npm run build
```

## Project Goals

The goal of AI Work Assistant is to reduce repetitive administrative work by bringing email intelligence, task management, document processing, meeting insights and follow-up automation into one centralized workspace.

The system is designed around modular integrations, reliable workflows and human oversight, allowing external services to be configured according to the user's requirements and available API access.