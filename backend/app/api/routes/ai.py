import json
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from ...core.database import get_db
from ...models.product import Product
from ...models.schemas import AIInsightRequest, ReviewSummary
from ...ai.recommendation import generate_recommendation, stream_recommendation
from ...ai.review_analyzer import analyze_reviews

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/recommend")
async def get_recommendation(
    req: AIInsightRequest,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Product).where(Product.id.in_(req.product_ids))
    )
    db_products = result.scalars().all()

    from ...models.schemas import ProductCreate, StoreEnum
    products = [
        ProductCreate(
            title=p.title,
            store=StoreEnum(p.store),
            url=p.url,
            price=p.price,
            rating=p.rating,
            review_count=p.review_count,
            free_shipping=p.free_shipping,
            delivery_date=p.delivery_date,
        )
        for p in db_products
    ]

    recommendation = await generate_recommendation(products, req.query or "product comparison")
    return recommendation


@router.get("/stream-insights")
async def stream_insights(product_ids: str, query: str = ""):
    ids = [i.strip() for i in product_ids.split(",")]

    async def generate():
        yield f"data: {json.dumps({'token': 'Analyzing products...'})}\n\n"
        async for token in stream_recommendation([], query):
            yield f"data: {json.dumps({'token': token})}\n\n"
        yield "data: {\"done\": true}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")


@router.post("/analyze-reviews", response_model=ReviewSummary)
async def analyze_product_reviews(
    product_id: str,
    reviews: list[str],
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    return await analyze_reviews(
        product_id=product_id,
        product_title=product.title,
        reviews=reviews,
        rating=product.rating or 0.0,
        review_count=product.review_count or 0,
    )
