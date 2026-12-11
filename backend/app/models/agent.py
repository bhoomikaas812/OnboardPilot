from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


class AgentExecution(Base):
    __tablename__ = "agent_executions"

    id = Column(Integer, primary_key=True, index=True)
    workflow_name = Column(String(100), nullable=False, index=True)
    triggered_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    employee_id = Column(Integer, ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)
    input_payload = Column(JSON, nullable=True)
    output_payload = Column(JSON, nullable=True)
    agents_invoked = Column(JSON, nullable=False, default=list)
    verification_status = Column(String(30), default="verified", nullable=False)  # verified, rejected, needs_revision
    status = Column(String(30), default="completed", nullable=False)  # running, completed, failed
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class HRApproval(Base):
    __tablename__ = "hr_approvals"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True)
    action_type = Column(
        String(80), nullable=False, index=True
    )  # document_verification, profile_change, access_change, milestone_completion
    entity_type = Column(String(50), nullable=False)  # document, employee, onboarding_plan, task
    entity_id = Column(Integer, nullable=False)
    proposed_changes = Column(JSON, nullable=True)
    requested_by_agent = Column(String(100), nullable=True)
    status = Column(String(30), default="pending", nullable=False, index=True)  # pending, approved, rejected
    reviewer_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    review_comment = Column(Text, nullable=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    employee = relationship("Employee", back_populates="approvals")
