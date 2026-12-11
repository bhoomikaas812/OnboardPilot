from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


class TrainingCourse(Base):
    __tablename__ = "training_courses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    target_designation = Column(String(120), nullable=True, index=True)
    department_name = Column(String(100), nullable=True)
    duration_hours = Column(Integer, default=2, nullable=False)
    provider = Column(String(100), default="Internal LMS", nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    assignments = relationship("EmployeeTraining", back_populates="course", cascade="all, delete-orphan")


class EmployeeTraining(Base):
    __tablename__ = "employee_training"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True)
    course_id = Column(Integer, ForeignKey("training_courses.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(String(30), default="assigned", nullable=False)  # assigned, in_progress, completed
    progress_percent = Column(Integer, default=0, nullable=False)
    recommended_by_agent = Column(String(100), nullable=True)
    assigned_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    completed_at = Column(DateTime(timezone=True), nullable=True)

    employee = relationship("Employee", back_populates="trainings")
    course = relationship("TrainingCourse", back_populates="assignments")
