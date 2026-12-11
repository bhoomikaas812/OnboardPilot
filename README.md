# OnboardPilot – AI-Powered Employee Onboarding Orchestration System

OnboardPilot is a full-stack Agentic AI employee onboarding platform built with **React + TypeScript + Tailwind CSS**, **FastAPI + SQLAlchemy + PostgreSQL**, and **LangGraph** orchestrating **seven cooperating AI agent roles** with **RAG-based company policy Q&A** and **Human-in-the-Loop HR Approvals**.

## Seven Cooperating LangGraph AI Agents
1. **Supervisor Agent** (`backend/app/agents/supervisor.py`): Routes incoming requests, maintains shared `OnboardingState`, and coordinates specialist agents.
2. **Employee Profile & Onboarding Agent** (`profile_agent.py`): Generates personalized 30/60/90-day onboarding plans.
3. **Documentation & Task Agent** (`task_agent.py`): Creates joining checklists, tasks, and document requirements.
4. **Training & Development Agent** (`training_agent.py`): Recommends role-based courses and learning paths.
5. **Company Policy RAG Agent** (`policy_rag_agent.py`): Extracts and indexes uploaded policy PDFs (`pypdf`) and answers questions strictly from retrieved chunks with page citations.
6. **Employee Check-in Agent** (`checkin_agent.py`): Summarizes weekly employee check-ins and suggests HR follow-ups.
7. **Verification Agent** (`verifier_agent.py`): Validates agent outputs, enforces citation requirements, and flags incomplete results.

## Quick Start (Local Development)

### 1. Environment Configuration
Copy `.env.example` to `.env` and configure your PostgreSQL URL and `GEMINI_API_KEY` (optional; if omitted, the system uses a deterministic local fallback so all workflows remain testable):
```bash
cp .env.example .env
```

### 2. Backend Setup (FastAPI + PostgreSQL)
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 3. Frontend Setup (React + Vite + Tailwind)
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`.

### Demo Credentials
- **HR Administrator**: `hr@onboardpilot.com` / `Admin@123`
- **Employee**: `alex@onboardpilot.com` / `Employee@123`

## Running Tests
```bash
cd backend
python -m pytest -v
```

## Cloud / Docker Deployment
```bash
docker compose up --build
```
