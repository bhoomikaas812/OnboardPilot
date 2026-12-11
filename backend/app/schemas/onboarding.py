from datetime import date, datetime
from typing import Any, List, Optional
from pydantic import BaseModel, Field


class OnboardingPlanOut(BaseModel):
    id: int
    employee_id: int
    title: str
    summary: Optional[str] = None
    milestones_30: List[Any] = []
    milestones_60: List[Any] = []
    milestones_90: List[Any] = []
    status: str
    generated_by_agent: str
    created_at: datetime

    model_config = {"from_attributes": True}


class OnboardingTaskCreate(BaseModel):
    employee_id: int
    plan_id: Optional[int] = None
    title: str = Field(min_length=2, max_length=200)
    description: Optional[str] = None
    category: str = "general"
    phase: str = "30_day"
    due_date: Optional[date] = None
    priority: str = "medium"


class OnboardingTaskUpdate(BaseModel):
    status: Optional[str] = Field(default=None, pattern="^(pending|in_progress|completed|overdue)$")
    title: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[date] = None
    priority: Optional[str] = None


class OnboardingTaskOut(BaseModel):
    id: int
    employee_id: int
    plan_id: Optional[int] = None
    title: str
    description: Optional[str] = None
    category: str
    phase: str
    due_date: Optional[date] = None
    status: str
    priority: str
    completed_at: Optional[datetime] = None
    created_at: datetime

    model_config = {"from_attributes": True}
