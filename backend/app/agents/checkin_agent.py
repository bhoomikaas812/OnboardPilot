from app.agents.llm import invoke_llm
from app.agents.state import OnboardingState


def checkin_agent_node(state: OnboardingState) -> OnboardingState:
    """Agent 6: Employee Check-in Agent - summarizes weekly feedback and suggests HR follow-ups."""
    invoked = list(state.get("agents_invoked", []))
    invoked.append("CheckInAgent")

    meta = state.get("metadata", {})
    week = meta.get("week_number", 1)
    mood = meta.get("mood_score", 4)
    accomplishments = meta.get("accomplishments", state.get("message", ""))
    challenges = meta.get("challenges", "None reported")
    support = meta.get("support_needed", "None")

    llm_summary = invoke_llm(
        "You are an HR Check-in Analyst. Summarize the employee's weekly check-in in 2 sentences and suggest 1-2 concrete HR follow-up actions.",
        f"Week {week}, Mood: {mood}/5, Accomplishments: {accomplishments}, Challenges: {challenges}, Support needed: {support}",
    )

    summary = llm_summary or (
        f"Week {week} Check-in (Mood {mood}/5): Employee reported progress on '{accomplishments[:120]}'. "
        f"Challenges noted: {challenges or 'None'}."
    )

    follow_ups = (
        "Schedule a 15-minute 1:1 with manager/HR to address reported blockers."
        if (mood <= 3 or (challenges and challenges.lower() != "none"))
        else "Continue current onboarding pace; no urgent HR intervention required."
    )

    return {
        **state,
        "agents_invoked": invoked,
        "checkin_summary": summary,
        "checkin_follow_ups": follow_ups,
        "final_message": summary,
    }
