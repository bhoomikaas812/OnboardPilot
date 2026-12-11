from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class CheckInCreate(BaseModel):
    week_number: int = Field(ge=1, le=52)
    mood_score: int = Field(ge=1, le=5)
    accomplishments: str = Field(min_length=5, max_length=2000)
    challenges: Optional[str] = None
    support_needed: Optional[str] = None


class CheckInOut(BaseModel):
    id: int
    employee_id: int
    employee_name: Optional[str] = None
    week_number: int
    mood_score: int
    accomplishments: str
    challenges: Optional[str] = None
    support_needed: Optional[str] = None
    ai_summary: Optional[str] = None
    follow_up_actions: Optional[str] = None
    hr_reviewed: str
    created_at: datetime

    model_config = {"from_attributes": True}
