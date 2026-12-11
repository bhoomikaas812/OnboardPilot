from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class AgentOrchestrateRequest(BaseModel):
    request_type: str = Field(
        pattern="^(onboarding_setup|policy_question|document_submission|weekly_checkin|general_assist)$"
    )
    employee_id: Optional[int] = None
    message: str = Field(min_length=2, max_length=2000)
    metadata: Optional[Dict[str, Any]] = None


class AgentOrchestrateResponse(BaseModel):
    execution_id: int
    workflow_name: str
    agents_invoked: List[str]
    verification_status: str
    verification_notes: Optional[str] = None
    result: Dict[str, Any]
    final_message: str


class HRApprovalOut(BaseModel):
    id: int
    employee_id: int
    employee_name: Optional[str] = None
    action_type: str
    entity_type: str
    entity_id: int
    proposed_changes: Optional[Dict[str, Any]] = None
    requested_by_agent: Optional[str] = None
    status: str
    reviewer_id: Optional[int] = None
    review_comment: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class HRApprovalDecision(BaseModel):
    decision: str = Field(pattern="^(approved|rejected)$")
    comment: Optional[str] = None
