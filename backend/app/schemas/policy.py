from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class PolicyOut(BaseModel):
    id: int
    title: str
    category: str
    file_name: str
    total_pages: int
    created_at: datetime

    model_config = {"from_attributes": True}


class PolicyQuestionRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)


class PolicyReference(BaseModel):
    policy_id: int
    policy_title: str
    page_number: int
    excerpt: str
    score: float


class PolicyAnswerResponse(BaseModel):
    question: str
    answer: str
    references: List[PolicyReference] = []
    verified: bool
    verification_notes: Optional[str] = None
    agents_invoked: List[str] = []
