from typing import Optional
from app.core.config import get_settings

settings = get_settings()


def has_live_llm() -> bool:
    return bool(
        settings.LLM_PROVIDER == "gemini"
        and settings.GEMINI_API_KEY
        and settings.GEMINI_API_KEY != "your-gemini-api-key-here"
    )


def invoke_llm(system_prompt: str, user_prompt: str) -> Optional[str]:
    """Invoke configured LLM (Gemini) if API key is present; returns None otherwise."""
    if not has_live_llm():
        return None
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
        from langchain_core.messages import HumanMessage, SystemMessage

        llm = ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL,
            google_api_key=settings.GEMINI_API_KEY,
            temperature=0.2,
        )
        response = llm.invoke(
            [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt),
            ]
        )
        return str(response.content)
    except Exception:
        return None
