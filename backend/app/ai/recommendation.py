from typing import List, Optional, AsyncIterator
import json
from openai import AsyncOpenAI
from ..core.config import settings
from ..models.schemas import ProductCreate, ProductResponse, AIRecommendation

_client: AsyncOpenAI | None = None


def _get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(api_key=settings.openai_api_key)
    return _client


def _score_product(p: ProductCreate) -> float:
    score = 0.0
    if p.rating:
        score += p.rating * 15
    if p.review_count:
        score += min(p.review_count / 100, 20)
    if p.free_shipping:
        score += 5
    if p.discount_percent:
        score += min(p.discount_percent / 5, 10)
    return score


async def generate_recommendation(
    products: List[ProductCreate | ProductResponse],
    query: str,
) -> AIRecommendation:
    if not products:
        return AIRecommendation(explanation="No products found for this query.")

    priced = [p for p in products if p.price is not None]

    best_overall_product = max(products, key=_score_product) if products else None
    cheapest_product = min(priced, key=lambda p: p.price) if priced else None
    best_value_product = _find_best_value(priced) if priced else None
    fastest_product = _find_fastest_delivery(products)

    summary_data = [
        {
            "store": p.store,
            "title": p.title[:80],
            "price": p.price,
            "rating": p.rating,
            "reviews": p.review_count,
            "free_shipping": p.free_shipping,
            "delivery": p.delivery_date,
        }
        for p in products[:8]
    ]

    client = _get_client()
    prompt = f"""You are an AI shopping advisor. A user searched for: "{query}"

Here are the top results from various stores:
{json.dumps(summary_data, indent=2)}

Provide a concise recommendation (3-4 sentences) explaining:
1. The best overall option and WHY (consider price, reviews, shipping, seller trust).
2. If someone is on a budget, which to choose.
3. Any caveats or warnings.

Be direct, specific, and mention store names. Sound like a knowledgeable friend, not a robot."""

    try:
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
            temperature=0.4,
            timeout=20,
        )
        explanation = response.choices[0].message.content or ""
    except Exception:
        explanation = _fallback_explanation(best_overall_product, cheapest_product)

    return AIRecommendation(
        best_overall=best_overall_product,
        cheapest=cheapest_product,
        best_value=best_value_product,
        fastest_delivery=fastest_product,
        explanation=explanation,
        confidence=0.85,
    )


async def stream_recommendation(
    products: List[ProductCreate | ProductResponse],
    query: str,
) -> AsyncIterator[str]:
    summary_data = [
        {"store": p.store, "title": p.title[:80], "price": p.price, "rating": p.rating}
        for p in products[:6]
    ]
    client = _get_client()
    prompt = f"""User searched for: "{query}". Products found: {json.dumps(summary_data)}

Give a detailed shopping recommendation. Be conversational, mention specific products, explain trade-offs, and give a clear winner."""

    stream = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        stream=True,
        max_tokens=500,
        temperature=0.5,
        timeout=30,
    )
    async for chunk in stream:
        delta = chunk.choices[0].delta.content
        if delta:
            yield delta


def _find_best_value(products: List[ProductCreate]) -> Optional[ProductCreate]:
    scored = []
    for p in products:
        if not p.price:
            continue
        value_score = 0.0
        if p.rating:
            value_score = p.rating / p.price * 100
        scored.append((value_score, p))
    if not scored:
        return None
    return max(scored, key=lambda x: x[0])[1]


def _find_fastest_delivery(products: List[ProductCreate]) -> Optional[ProductCreate]:
    for p in products:
        if p.delivery_date and ("today" in p.delivery_date.lower() or "tomorrow" in p.delivery_date.lower()):
            return p
    free_ship = [p for p in products if p.free_shipping]
    return free_ship[0] if free_ship else (products[0] if products else None)


def _fallback_explanation(best: Optional[ProductCreate], cheap: Optional[ProductCreate]) -> str:
    parts = []
    if best:
        parts.append(f"Top pick is the listing from {best.store} with a rating of {best.rating}/5.")
    if cheap and cheap != best:
        parts.append(f"For best price, consider {cheap.store} at ${cheap.price:.2f}.")
    return " ".join(parts) or "Multiple options available. Compare based on your priorities."
