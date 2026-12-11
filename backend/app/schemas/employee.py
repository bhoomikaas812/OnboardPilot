from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class DepartmentOut(BaseModel):
    id: int
    name: str
    description: Optional[str] = None

    model_config = {"from_attributes": True}


class EmployeeCreate(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=150)
    password: str = Field(default="Welcome@123", min_length=6)
    department_id: Optional[int] = None
    designation: str = Field(min_length=2, max_length=120)
    joining_date: date
    manager_name: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    auto_generate_onboarding: bool = True


class EmployeeUpdate(BaseModel):
    full_name: Optional[str] = None
    department_id: Optional[int] = None
    designation: Optional[str] = None
    joining_date: Optional[date] = None
    manager_name: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    onboarding_status: Optional[str] = None
    is_active: Optional[bool] = None


class EmployeeOut(BaseModel):
    id: int
    user_id: int
    employee_code: str
    full_name: str
    email: str
    department_id: Optional[int] = None
    department_name: Optional[str] = None
    designation: str
    joining_date: date
    manager_name: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    onboarding_status: str
    is_active: bool
    activation_status: str = "active"
    activation_link: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}
