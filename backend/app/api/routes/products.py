from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, insert
import structlog

from ...core.database import get_db
from ...models.product import Product, PriceHistory, PriceAlert
from ...models.schemas import (
    ProductResponse, ProductDetailResponse, PriceAlertCreate,
    PriceAlertResponse, PriceHistoryPoint, ReviewSummary
)
from ...ai.review_analyzer import analyze_reviews

log = structlog.get_logger()
router = APIRouter(prefix="/products", tags=["products"])


@router.get("/{product_id}", response_model=ProductDetailResponse)
async def get_product(
    product_id: str,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    history_result = await db.execute(
        select(PriceHistory)
        .where(PriceHistory.product_id == product_id)
        .order_by(PriceHistory.recorded_at.desc())
        .limit(90)
    )
    history = history_result.scalars().all()

    review_summary = ReviewSummary(
        product_id=product_id,
        summary="Review analysis requires scraped review data.",
    )

    similar_result = await db.execute(
        select(Product)
        .where(
            Product.normalized_group_id == product.normalized_group_id,
            Product.id != product_id,
        )
        .limit(5)
    )
    similar = similar_result.scalars().all()

    return ProductDetailResponse(
        **{c.key: getattr(product, c.key) for c in product.__table__.columns},
        price_history=[PriceHistoryPoint(price=h.price, recorded_at=h.recorded_at) for h in history],
        review_summary=review_summary,
        similar_products=[ProductResponse(**{c.key: getattr(p, c.key) for c in p.__table__.columns}) for p in similar],
    )


@router.post("/{product_id}/alerts", response_model=PriceAlertResponse, status_code=201)
async def create_price_alert(
    product_id: str,
    alert: PriceAlertCreate,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Product).where(Product.id == product_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Product not found")

    import uuid
    new_alert = PriceAlert(
        id=str(uuid.uuid4()),
        product_id=product_id,
        user_email=alert.user_email,
        target_price=alert.target_price,
    )
    db.add(new_alert)
    await db.flush()

    return PriceAlertResponse(
        id=new_alert.id,
        product_id=new_alert.product_id,
        user_email=new_alert.user_email,
        target_price=new_alert.target_price,
        is_active=new_alert.is_active,
        created_at=new_alert.created_at,
    )


@router.get("/alerts/{email}", response_model=list[PriceAlertResponse])
async def get_user_alerts(
    email: str,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(PriceAlert)
        .where(PriceAlert.user_email == email, PriceAlert.is_active == True)
        .order_by(PriceAlert.created_at.desc())
    )
    return result.scalars().all()
