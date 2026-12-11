from functools import partial
from langgraph.graph import END, StateGraph
from sqlalchemy.orm import Session
from app.agents.checkin_agent import checkin_agent_node
from app.agents.policy_rag_agent import policy_rag_agent_node
from app.agents.profile_agent import profile_agent_node
from app.agents.state import OnboardingState
from app.agents.supervisor import supervisor_node
from app.agents.task_agent import task_agent_node
from app.agents.training_agent import training_agent_node
from app.agents.verifier_agent import verifier_agent_node


def _route_from_supervisor(state: OnboardingState) -> str:
    next_agents = state.get("next_agents", [])
    if not next_agents:
        return "verifier_agent"
    return next_agents[0]


def _route_after_profile(state: OnboardingState) -> str:
    if "task_agent" in state.get("next_agents", []):
        return "task_agent"
    return "verifier_agent"


def _route_after_task(state: OnboardingState) -> str:
    if "training_agent" in state.get("next_agents", []):
        return "training_agent"
    return "verifier_agent"


def build_onboarding_graph(db: Session | None = None):
    """Build and compile the 7-agent LangGraph StateGraph."""
    workflow = StateGraph(OnboardingState)

    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("profile_agent", profile_agent_node)
    workflow.add_node("task_agent", task_agent_node)
    workflow.add_node("training_agent", partial(training_agent_node, db=db))
    workflow.add_node("policy_rag_agent", partial(policy_rag_agent_node, db=db))
    workflow.add_node("checkin_agent", checkin_agent_node)
    workflow.add_node("verifier_agent", verifier_agent_node)

    workflow.set_entry_point("supervisor")

    workflow.add_conditional_edges(
        "supervisor",
        _route_from_supervisor,
        {
            "profile_agent": "profile_agent",
            "task_agent": "task_agent",
            "training_agent": "training_agent",
            "policy_rag_agent": "policy_rag_agent",
            "checkin_agent": "checkin_agent",
            "verifier_agent": "verifier_agent",
        },
    )

    workflow.add_conditional_edges(
        "profile_agent",
        _route_after_profile,
        {"task_agent": "task_agent", "verifier_agent": "verifier_agent"},
    )
    workflow.add_conditional_edges(
        "task_agent",
        _route_after_task,
        {"training_agent": "training_agent", "verifier_agent": "verifier_agent"},
    )

    workflow.add_edge("training_agent", "verifier_agent")
    workflow.add_edge("policy_rag_agent", "verifier_agent")
    workflow.add_edge("checkin_agent", "verifier_agent")
    workflow.add_edge("verifier_agent", END)

    return workflow.compile()


def run_agent_workflow(initial_state: OnboardingState, db: Session | None = None) -> OnboardingState:
    graph = build_onboarding_graph(db=db)
    return graph.invoke(initial_state)
