from typing import List
import json
from openai import AsyncOpenAI
from ..core.config import settings
from ..models.schemas import ReviewSummary

_client: AsyncOpenAI | None = None


def _get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(api_key=settings.openai_api_key)
    return _client


async def analyze_reviews(
    product_id: str,
    product_title: str,
    reviews: List[str],
    rating: float = 0.0,
    review_count: int = 0,
) -> ReviewSummary:
    if not reviews:
        return ReviewSummary(
            product_id=product_id,
            summary="No reviews available to analyze.",
            total_analyzed=0,
        )

    sample = reviews[:20]
    client = _get_client()

    prompt = f"""Analyze these customer reviews for "{product_title}":

Reviews:
{json.dumps(sample, indent=2)}

Product has {review_count} total reviews with average rating {rating}/5.

Return a JSON object with:
{{
  "pros": ["list", "of", "top", "3-5", "pros"],
  "cons": ["list", "of", "top", "3-5", "cons"],
  "summary": "2-3 sentence summary of customer sentiment",
  "sentiment_score": 0.0-1.0,
  "fake_review_warning": true/false,
  "fake_review_reason": "reason if flagged"
}}

For fake_review_warning: flag if reviews are suspiciously short, repetitive, or overwhelmingly 5-star with no detail.
Respond ONLY with valid JSON."""

    try:
        response = await client.chat.completions.create(
            model=settings.openai_model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=400,
            temperature=0.2,
            response_format={"type": "json_object"},
        )
        data = json.loads(response.choices[0].message.content or "{}")
    except Exception:
        data = {}

    return ReviewSummary(
        product_id=product_id,
        pros=data.get("pros", []),
        cons=data.get("cons", []),
        summary=data.get("summary", "Review analysis unavailable."),
        sentiment_score=float(data.get("sentiment_score", 0.0)),
        fake_review_warning=bool(data.get("fake_review_warning", False)),
        total_analyzed=len(sample),
    )
