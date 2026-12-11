from sqlalchemy.orm import Session
from app.agents.llm import invoke_llm
from app.agents.state import OnboardingState
from app.services.rag_service import search_policy_chunks


def policy_rag_agent_node(state: OnboardingState, db: Session | None = None) -> OnboardingState:
    """Agent 5: Company Policy RAG Agent - answers questions strictly from uploaded policy PDFs."""
    invoked = list(state.get("agents_invoked", []))
    invoked.append("PolicyRAGAgent")

    question = state.get("message", "")
    if db is None:
        return {
            **state,
            "agents_invoked": invoked,
            "policy_answer": "Policy database session is unavailable.",
            "policy_references": [],
            "final_message": "Policy database session is unavailable.",
        }

    results = search_policy_chunks(db, question, top_k=3)
    relevant = [(chunk, policy, score) for chunk, policy, score in results if score >= 0.22]

    if not relevant:
        no_ans = (
            "The uploaded company policy documents do not contain information to answer this question. "
            "Please contact HR or upload the relevant policy PDF."
        )
        return {
            **state,
            "agents_invoked": invoked,
            "policy_answer": no_ans,
            "policy_references": [],
            "final_message": no_ans,
        }

    references = [
        {
            "policy_id": policy.id,
            "policy_title": policy.title,
            "page_number": chunk.page_number,
            "excerpt": chunk.content[:260] + ("..." if len(chunk.content) > 260 else ""),
            "score": score,
        }
        for chunk, policy, score in relevant
    ]

    context_text = "\n\n".join(
        f"[{policy.title}, Page {chunk.page_number}]: {chunk.content}"
        for chunk, policy, _ in relevant
    )

    llm_answer = invoke_llm(
        "You are the Company Policy RAG Agent. Answer ONLY using the provided policy excerpts. "
        "Cite the policy title and page number. If the excerpts do not answer the question, state that clearly.",
        f"Question: {question}\n\nPolicy Excerpts:\n{context_text}",
    )

    if not llm_answer:
        top_chunk, top_policy, _ = relevant[0]
        llm_answer = (
            f"Based on **{top_policy.title}** (Page {top_chunk.page_number}):\n\n"
            f"{top_chunk.content}"
        )

    return {
        **state,
        "agents_invoked": invoked,
        "policy_answer": llm_answer,
        "policy_references": references,
        "final_message": llm_answer,
    }
