from datetime import date, datetime, timezone
from sqlalchemy import Boolean, Column, Date, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    employees = relationship("Employee", back_populates="department")


class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    employee_code = Column(String(50), unique=True, nullable=False, index=True)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    designation = Column(String(120), nullable=False)
    joining_date = Column(Date, nullable=False, default=date.today)
    manager_name = Column(String(150), nullable=True)
    phone = Column(String(30), nullable=True)
    location = Column(String(100), nullable=True)
    onboarding_status = Column(
        String(30), default="in_progress", nullable=False, index=True
    )  # not_started, in_progress, completed
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    user = relationship("User", back_populates="employee")
    department = relationship("Department", back_populates="employees")
    onboarding_plans = relationship("OnboardingPlan", back_populates="employee", cascade="all, delete-orphan")
    tasks = relationship("OnboardingTask", back_populates="employee", cascade="all, delete-orphan")
    documents = relationship("EmployeeDocument", back_populates="employee", cascade="all, delete-orphan")
    trainings = relationship("EmployeeTraining", back_populates="employee", cascade="all, delete-orphan")
    checkins = relationship("CheckIn", back_populates="employee", cascade="all, delete-orphan")
    approvals = relationship("HRApproval", back_populates="employee", cascade="all, delete-orphan")
