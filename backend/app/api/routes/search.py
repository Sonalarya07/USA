import json
import uuid
from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse
import structlog

from ...models.schemas import SearchRequest, SearchResponse, ProductResponse
from ...scrapers.manager import get_scraper_manager
from ...ai.recommendation import stream_recommendation
from ...services.website_metadata import get_website_metadata, extract_domain
from ...product_intelligence.engine import product_intelligence_engine as pi_engine

log = structlog.get_logger()
router = APIRouter(prefix="/search", tags=["search"])


async def _try_cache_get(key: str):
    try:
        from ...core.redis_client import cache_get
        return await cache_get(key)
    except Exception:
        return None


async def _try_cache_set(key: str, value: str, ttl: int = 300):
    try:
        from ...core.redis_client import cache_set
        await cache_set(key, value, ttl)
    except Exception:
        pass


async def _try_db_log(query: str, result_count: int):
    try:
        from ...core.database import AsyncSessionLocal
        from ...models.product import SearchQuery
        async with AsyncSessionLocal() as session:
            session.add(SearchQuery(
                id=str(uuid.uuid4()),
                query=query,
                result_count=result_count,
            ))
            await session.commit()
    except Exception:
        pass


@router.post("", response_model=SearchResponse)
async def search_products(req: SearchRequest):
    cache_key = f"search:{req.query.lower()}:{','.join(s for s in (req.stores or []))}"

    cached = await _try_cache_get(cache_key)
    if cached:
        return SearchResponse(**json.loads(cached))

    manager = get_scraper_manager()
    raw_products = await manager.search_all(req.query, req.stores)

    if req.max_price:
        raw_products = [p for p in raw_products if p.price is None or p.price <= req.max_price]
    if req.min_rating:
        raw_products = [p for p in raw_products if p.rating is None or p.rating >= req.min_rating]

    # Convert to ProductResponse (with IDs)
    product_responses = [
        ProductResponse(**p.model_dump(), id=str(uuid.uuid4()), scraped_at=None)
        for p in raw_products
    ]

    # Enrich with website trust ratings (instant — from in-memory cache)
    for pr in product_responses:
        meta = await get_website_metadata(pr.url)
        pr.website_rating = meta

    search_id = str(uuid.uuid4())

    # Run product intelligence analysis
    product_dicts = [pr.model_dump() for pr in product_responses]
    intelligence = None
    try:
        intelligence = await pi_engine.analyze(req.query, product_dicts)
    except Exception as e:
        log.warning("product_intelligence_failed", error=str(e))

    response = SearchResponse(
        query=req.query,
        total=len(product_responses),
        products=product_responses,
        ai_recommendation=None,
        search_id=search_id,
        intelligence_analysis=intelligence.model_dump() if intelligence else None,
    )

    await _try_cache_set(cache_key, response.model_dump_json())
    await _try_db_log(req.query, len(product_responses))

    return response


@router.get("/stream")
async def stream_search_insights(
    query: str = Query(..., min_length=1),
    stores: str = Query(default="amazon,walmart,bestbuy"),
):
    manager = get_scraper_manager()
    from ...models.schemas import StoreEnum
    store_enums = [StoreEnum(s) for s in stores.split(",") if s.strip() in StoreEnum.__members__]
    products = await manager.search_all(query, store_enums or None)

    async def event_stream():
        async for token in stream_recommendation(products, query):
            yield f"data: {json.dumps({'token': token})}\n\n"
        yield 'data: {"done": true}\n\n'

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.get("/suggestions")
async def search_suggestions(q: str = Query(..., min_length=1)):
    try:
        from ...core.database import AsyncSessionLocal
        from ...models.product import SearchQuery
        from sqlalchemy import select, func
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(SearchQuery.query, func.count(SearchQuery.id).label("count"))
                .where(SearchQuery.query.ilike(f"{q}%"))
                .group_by(SearchQuery.query)
                .order_by(func.count(SearchQuery.id).desc())
                .limit(8)
            )
            return [{"query": r.query, "count": r.count} for r in result.all()]
    except Exception:
        return []


@router.get("/history")
async def search_history(session_id: str = Query(...)):
    try:
        from ...core.database import AsyncSessionLocal
        from ...models.product import SearchQuery
        from sqlalchemy import select
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(SearchQuery)
                .where(SearchQuery.session_id == session_id)
                .order_by(SearchQuery.created_at.desc())
                .limit(20)
            )
            return result.scalars().all()
    except Exception:
        return []
