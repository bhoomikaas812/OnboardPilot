from sqlalchemy.orm import Session
from app.agents.state import OnboardingState
from app.models.training import TrainingCourse


def training_agent_node(state: OnboardingState, db: Session | None = None) -> OnboardingState:
    """Agent 4: Training & Development Agent - recommends role-based courses."""
    invoked = list(state.get("agents_invoked", []))
    invoked.append("TrainingAgent")

    profile = state.get("employee_profile", {})
    designation = (profile.get("designation") or "").lower()
    department = (profile.get("department_name") or "").lower()

    recommended = []
    if db is not None:
        courses = db.query(TrainingCourse).all()
        for c in courses:
            target = (c.target_designation or "").lower()
            dept = (c.department_name or "").lower()
            if target in ("all", "") or (designation and target in designation) or (department and dept == department):
                recommended.append(
                    {
                        "course_id": c.id,
                        "title": c.title,
                        "duration_hours": c.duration_hours,
                        "provider": c.provider,
                    }
                )

    if not recommended:
        recommended = [
            {
                "course_id": None,
                "title": "Information Security & Data Privacy",
                "duration_hours": 2,
                "provider": "OnboardPilot Academy",
            },
            {
                "course_id": None,
                "title": "Workplace Ethics & Inclusive Leadership",
                "duration_hours": 2,
                "provider": "OnboardPilot Academy",
            },
        ]

    return {
        **state,
        "agents_invoked": invoked,
        "recommended_courses": recommended[:4],
        "final_message": state.get("final_message")
        or f"Recommended {len(recommended[:4])} role-based training courses.",
    }
