from typing import List
import numpy as np
from openai import AsyncOpenAI
from ..core.config import settings

_client: AsyncOpenAI | None = None


def _get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(api_key=settings.openai_api_key)
    return _client


async def get_embedding(text: str) -> List[float]:
    client = _get_client()
    response = await client.embeddings.create(
        model=settings.openai_embedding_model,
        input=text[:8000],
    )
    return response.data[0].embedding


async def get_embeddings_batch(texts: List[str]) -> List[List[float]]:
    client = _get_client()
    clean = [t[:8000] for t in texts]
    response = await client.embeddings.create(
        model=settings.openai_embedding_model,
        input=clean,
    )
    return [item.embedding for item in sorted(response.data, key=lambda x: x.index)]


def cosine_similarity(a: List[float], b: List[float]) -> float:
    va = np.array(a)
    vb = np.array(b)
    denom = np.linalg.norm(va) * np.linalg.norm(vb)
    if denom == 0:
        return 0.0
    return float(np.dot(va, vb) / denom)
