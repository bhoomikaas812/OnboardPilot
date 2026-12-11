import hashlib
import math
import re
from typing import List, Tuple
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.models.policy import CompanyPolicy, PolicyDocumentChunk

settings = get_settings()


def _fallback_embedding(text: str, dim: int = 128) -> List[float]:
    """Deterministic local n-gram/word-hash embedding for offline/no-API-key environments."""
    vec = [0.0] * dim
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    if not tokens:
        return vec
    for tok in tokens:
        digest = hashlib.sha256(tok.encode("utf-8")).digest()
        idx = int.from_bytes(digest[:4], "big") % dim
        sign = 1.0 if (digest[4] % 2 == 0) else -1.0
        vec[idx] += sign
    norm = math.sqrt(sum(v * v for v in vec))
    if norm > 0:
        vec = [v / norm for v in vec]
    return vec


def get_embedding(text: str) -> List[float]:
    """Generate embedding using Gemini if configured, otherwise deterministic local embedding."""
    if settings.GEMINI_API_KEY and settings.GEMINI_API_KEY != "your-gemini-api-key-here":
        try:
            from langchain_google_genai import GoogleGenerativeAIEmbeddings

            embedder = GoogleGenerativeAIEmbeddings(
                model="models/embedding-001",
                google_api_key=settings.GEMINI_API_KEY,
            )
            return embedder.embed_query(text)
        except Exception:
            pass
    return _fallback_embedding(text)


def cosine_similarity(a: List[float], b: List[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return dot / (na * nb)


def search_policy_chunks(
    db: Session, query: str, top_k: int = 4
) -> List[Tuple[PolicyDocumentChunk, CompanyPolicy, float]]:
    """Search indexed policy chunks by cosine similarity + keyword boost."""
    query_vec = get_embedding(query)
    query_tokens = set(re.findall(r"[a-z0-9]+", query.lower()))

    rows = (
        db.query(PolicyDocumentChunk, CompanyPolicy)
        .join(CompanyPolicy, PolicyDocumentChunk.policy_id == CompanyPolicy.id)
        .all()
    )

    scored: List[Tuple[PolicyDocumentChunk, CompanyPolicy, float]] = []
    for chunk, policy in rows:
        vec = chunk.embedding or _fallback_embedding(chunk.content)
        sim = cosine_similarity(query_vec, vec)
        chunk_tokens = set(re.findall(r"[a-z0-9]+", chunk.content.lower()))
        overlap = len(query_tokens & chunk_tokens) / max(1, len(query_tokens))
        score = 0.65 * max(0.0, sim) + 0.35 * overlap
        scored.append((chunk, policy, round(score, 4)))

    scored.sort(key=lambda item: item[2], reverse=True)
    return scored[:top_k]
