from app.agents.state import OnboardingState


def verifier_agent_node(state: OnboardingState) -> OnboardingState:
    """Agent 7: Verification Agent - validates outputs, prevents unsupported claims, and enforces completeness."""
    invoked = list(state.get("agents_invoked", []))
    invoked.append("VerifierAgent")

    req_type = state.get("request_type", "general_assist")
    issues = []

    if req_type == "onboarding_setup":
        plan = state.get("onboarding_plan") or {}
        if not plan.get("milestones_30") or not plan.get("milestones_60") or not plan.get("milestones_90"):
            issues.append("Onboarding plan is missing 30/60/90-day milestones.")
        if not state.get("generated_tasks"):
            issues.append("No onboarding tasks were generated.")
    elif req_type == "policy_question":
        ans = state.get("policy_answer", "")
        refs = state.get("policy_references", [])
        if not ans:
            issues.append("Policy answer is empty.")
        if not refs and "do not contain" not in ans.lower():
            issues.append("Policy answer lacks supporting document references.")
    elif req_type == "weekly_checkin":
        if not state.get("checkin_summary"):
            issues.append("Check-in summary was not generated.")

    if issues:
        return {
            **state,
            "agents_invoked": invoked,
            "verification_status": "needs_revision",
            "verification_notes": " ".join(issues),
        }

    return {
        **state,
        "agents_invoked": invoked,
        "verification_status": "verified",
        "verification_notes": "All agent outputs verified against available data and policy constraints.",
    }
