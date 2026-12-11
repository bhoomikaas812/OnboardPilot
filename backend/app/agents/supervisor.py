from app.agents.state import OnboardingState


def supervisor_node(state: OnboardingState) -> OnboardingState:
    """Agent 1: Supervisor Agent - analyzes request_type and routes to specialist agents."""
    req_type = state.get("request_type", "general_assist")
    invoked = list(state.get("agents_invoked", []))
    if "SupervisorAgent" not in invoked:
        invoked.append("SupervisorAgent")

    if req_type == "onboarding_setup":
        next_agents = ["profile_agent", "task_agent", "training_agent", "verifier_agent"]
    elif req_type == "policy_question":
        next_agents = ["policy_rag_agent", "verifier_agent"]
    elif req_type == "document_submission":
        next_agents = ["task_agent", "verifier_agent"]
    elif req_type == "weekly_checkin":
        next_agents = ["checkin_agent", "verifier_agent"]
    else:
        msg = (state.get("message") or "").lower()
        if any(k in msg for k in ["policy", "leave", "remote", "holiday", "handbook", "benefit"]):
            next_agents = ["policy_rag_agent", "verifier_agent"]
        elif any(k in msg for k in ["check-in", "checkin", "feedback", "week"]):
            next_agents = ["checkin_agent", "verifier_agent"]
        elif any(k in msg for k in ["training", "course", "learn"]):
            next_agents = ["training_agent", "verifier_agent"]
        elif any(k in msg for k in ["task", "document", "checklist"]):
            next_agents = ["task_agent", "verifier_agent"]
        else:
            next_agents = ["profile_agent", "verifier_agent"]

    return {
        **state,
        "agents_invoked": invoked,
        "next_agents": next_agents,
    }
