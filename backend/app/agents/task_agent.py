from datetime import date, timedelta
from app.agents.state import OnboardingState


def task_agent_node(state: OnboardingState) -> OnboardingState:
    """Agent 3: Documentation & Task Agent - creates document checklists and joining tasks."""
    invoked = list(state.get("agents_invoked", []))
    invoked.append("TaskAgent")

    profile = state.get("employee_profile", {})
    designation = profile.get("designation", "Employee")
    today = date.today()

    tasks = [
        {
            "title": "Submit Government ID & Tax Forms",
            "description": "Upload government-issued ID and tax withholding forms for HR verification.",
            "category": "documentation",
            "phase": "30_day",
            "due_date": (today + timedelta(days=5)).isoformat(),
            "priority": "high",
        },
        {
            "title": "Sign NDA & Employment Agreement",
            "description": "Review and upload signed confidentiality and employment agreements.",
            "category": "documentation",
            "phase": "30_day",
            "due_date": (today + timedelta(days=7)).isoformat(),
            "priority": "high",
        },
        {
            "title": f"Complete {designation} Workspace & Tool Setup",
            "description": "Configure email, SSO, Slack/Teams, and role-specific software.",
            "category": "joining",
            "phase": "30_day",
            "due_date": (today + timedelta(days=3)).isoformat(),
            "priority": "high",
        },
        {
            "title": "30-Day Manager Alignment Meeting",
            "description": "Review 30-day goals and expectations with your reporting manager.",
            "category": "milestone",
            "phase": "30_day",
            "due_date": (today + timedelta(days=25)).isoformat(),
            "priority": "medium",
        },
        {
            "title": "60-Day Role Contribution Review",
            "description": "Present key deliverables and gather peer feedback.",
            "category": "milestone",
            "phase": "60_day",
            "due_date": (today + timedelta(days=55)).isoformat(),
            "priority": "medium",
        },
    ]

    checklist = [
        "Government ID Proof",
        "Tax Withholding Form",
        "Signed NDA",
        "Bank Direct Deposit",
    ]

    return {
        **state,
        "agents_invoked": invoked,
        "generated_tasks": tasks,
        "document_checklist": checklist,
        "final_message": state.get("final_message")
        or f"Generated {len(tasks)} onboarding tasks and {len(checklist)} required document items.",
    }
