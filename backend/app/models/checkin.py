from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


class CheckIn(Base):
    __tablename__ = "checkins"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True)
    week_number = Column(Integer, nullable=False)
    mood_score = Column(Integer, default=4, nullable=False)  # 1-5
    accomplishments = Column(Text, nullable=False)
    challenges = Column(Text, nullable=True)
    support_needed = Column(Text, nullable=True)
    ai_summary = Column(Text, nullable=True)
    follow_up_actions = Column(Text, nullable=True)
    hr_reviewed = Column(String(20), default="pending", nullable=False)  # pending, reviewed
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    employee = relationship("Employee", back_populates="checkins")
