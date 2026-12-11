from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import (
    agents,
    approvals,
    auth,
    checkins,
    documents,
    employees,
    onboarding,
    policies,
    reports,
    training,
)
from app.core.config import get_settings
from app.core.database import Base, SessionLocal, engine
from app.services.seed_service import seed_initial_data

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_initial_data(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="OnboardPilot API",
    description="AI-Powered Employee Onboarding Orchestration System with 7 Cooperating LangGraph Agents",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(employees.router)
app.include_router(onboarding.router)
app.include_router(documents.router)
app.include_router(training.router)
app.include_router(policies.router)
app.include_router(checkins.router)
app.include_router(approvals.router)
app.include_router(reports.router)
app.include_router(agents.router)


@app.get("/api/health")
def health_check():
    return {"status": "healthy", "app": settings.APP_NAME}
