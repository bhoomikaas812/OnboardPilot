from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class TrainingCourseCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    description: Optional[str] = None
    target_designation: Optional[str] = None
    department_name: Optional[str] = None
    duration_hours: int = Field(default=2, ge=1, le=200)
    provider: str = "Internal LMS"


class TrainingCourseOut(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    target_designation: Optional[str] = None
    department_name: Optional[str] = None
    duration_hours: int
    provider: str
    created_at: datetime

    model_config = {"from_attributes": True}


class AssignTrainingRequest(BaseModel):
    employee_id: int
    course_id: int


class BulkAssignTrainingRequest(BaseModel):
    course_id: int
    employee_ids: List[int] = Field(min_length=1)


class EmployeeTrainingUpdate(BaseModel):
    status: Optional[str] = Field(default=None, pattern="^(assigned|in_progress|completed)$")
    progress_percent: Optional[int] = Field(default=None, ge=0, le=100)


class EmployeeTrainingOut(BaseModel):
    id: int
    employee_id: int
    employee_name: Optional[str] = None
    course_id: int
    course_title: Optional[str] = None
    course_description: Optional[str] = None
    duration_hours: Optional[int] = None
    status: str
    progress_percent: int
    recommended_by_agent: Optional[str] = None
    assigned_at: datetime
    completed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
