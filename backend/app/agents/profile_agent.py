from app.agents.llm import invoke_llm
from app.agents.state import OnboardingState


def profile_agent_node(state: OnboardingState) -> OnboardingState:
    """Agent 2: Employee Profile & Onboarding Agent - generates 30/60/90-day onboarding plans."""
    invoked = list(state.get("agents_invoked", []))
    invoked.append("ProfileAgent")

    profile = state.get("employee_profile", {})
    name = profile.get("full_name", "New Employee")
    designation = profile.get("designation", "Team Member")
    department = profile.get("department_name", "General")
    joining_date = profile.get("joining_date", "Today")

    llm_summary = invoke_llm(
        "You are an HR Onboarding Architect. Write a concise 2-sentence onboarding plan summary.",
        f"Employee: {name}, Role: {designation}, Department: {department}, Joining: {joining_date}.",
    )

    plan = {
        "title": f"90-Day Onboarding Plan - {name} ({designation})",
        "summary": llm_summary
        or f"Structured 30/60/90-day onboarding roadmap for {name} joining {department} as {designation} on {joining_date}.",
        "milestones_30": [
            f"Complete IT setup, accounts, and {department} tool access",
            "Review company policies and complete mandatory compliance training",
            f"Shadow {designation} workflows and complete initial starter tasks",
        ],
        "milestones_60": [
            f"Deliver first independent {designation} milestone",
            "Complete role-specific technical and domain training",
            "Conduct 60-day alignment check-in with manager",
        ],
        "milestones_90": [
            f"Operate at full {designation} productivity and ownership",
            "Contribute to cross-functional team initiatives",
            "Complete 90-day onboarding evaluation with HR",
        ],
    }

    return {
        **state,
        "agents_invoked": invoked,
        "onboarding_plan": plan,
        "final_message": plan["summary"],
    }
