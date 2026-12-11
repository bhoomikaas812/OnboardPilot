from datetime import date, datetime, timezone
from sqlalchemy import Column, Date, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


class OnboardingPlan(Base):
    __tablename__ = "onboarding_plans"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    summary = Column(Text, nullable=True)
    milestones_30 = Column(JSON, nullable=False, default=list)
    milestones_60 = Column(JSON, nullable=False, default=list)
    milestones_90 = Column(JSON, nullable=False, default=list)
    status = Column(String(30), default="active", nullable=False)  # draft, active, completed
    generated_by_agent = Column(String(100), default="ProfileAgent", nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    employee = relationship("Employee", back_populates="onboarding_plans")
    tasks = relationship("OnboardingTask", back_populates="plan", cascade="all, delete-orphan")


class OnboardingTask(Base):
    __tablename__ = "onboarding_tasks"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True)
    plan_id = Column(Integer, ForeignKey("onboarding_plans.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(50), default="general", nullable=False)  # joining, documentation, training, milestone
    phase = Column(String(20), default="30_day", nullable=False)  # 30_day, 60_day, 90_day
    due_date = Column(Date, nullable=True)
    status = Column(String(30), default="pending", nullable=False, index=True)  # pending, in_progress, completed, overdue
    priority = Column(String(20), default="medium", nullable=False)  # low, medium, high
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    employee = relationship("Employee", back_populates="tasks")
    plan = relationship("OnboardingPlan", back_populates="tasks")
