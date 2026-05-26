import asyncio
from .celery_app import celery_app
import structlog

log = structlog.get_logger()


@celery_app.task
def check_price_alerts():
    async def _check():
        from ..core.database import AsyncSessionLocal
        from ..models.product import PriceAlert, Product
        from sqlalchemy import select

        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(PriceAlert).where(PriceAlert.is_active == True).limit(500)
            )
            alerts = result.scalars().all()

            triggered = 0
            for alert in alerts:
                prod_result = await session.execute(
                    select(Product).where(Product.id == alert.product_id)
                )
                product = prod_result.scalar_one_or_none()
                if product and product.price and product.price <= alert.target_price:
                    alert.is_active = False
                    from datetime import datetime, timezone
                    alert.triggered_at = datetime.now(timezone.utc)
                    triggered += 1
                    log.info("price_alert_triggered", product=product.title, price=product.price)

            await session.commit()
            return triggered

    loop = asyncio.new_event_loop()
    count = loop.run_until_complete(_check())
    loop.close()
    log.info("alerts_checked", triggered=count)
