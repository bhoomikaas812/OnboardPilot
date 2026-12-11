from typing import Any, Dict, List, Optional, TypedDict


class OnboardingState(TypedDict, total=False):
    request_type: str  # onboarding_setup, policy_question, document_submission, weekly_checkin, general_assist
    message: str
    employee_id: Optional[int]
    employee_profile: Dict[str, Any]
    metadata: Dict[str, Any]

    # Routing & orchestration
    next_agents: List[str]
    agents_invoked: List[str]

    # Specialist outputs
    onboarding_plan: Dict[str, Any]
    generated_tasks: List[Dict[str, Any]]
    document_checklist: List[str]
    recommended_courses: List[Dict[str, Any]]
    policy_answer: str
    policy_references: List[Dict[str, Any]]
    checkin_summary: str
    checkin_follow_ups: str

    # Verification
    verification_status: str  # verified, needs_revision, rejected
    verification_notes: str
    final_message: str
    error: Optional[str]
