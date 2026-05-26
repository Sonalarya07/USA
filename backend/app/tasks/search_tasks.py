import asyncio
from .celery_app import celery_app
from ..scrapers.manager import get_scraper_manager


@celery_app.task(bind=True, max_retries=3)
def background_search(self, query: str, stores: list[str] | None = None):
    async def _run():
        manager = get_scraper_manager()
        store_enums = None
        if stores:
            from ..models.schemas import StoreEnum
            store_enums = [StoreEnum(s) for s in stores]
        return await manager.search_all(query, store_enums)

    try:
        loop = asyncio.new_event_loop()
        results = loop.run_until_complete(_run())
        loop.close()
        return {"status": "done", "count": len(results)}
    except Exception as exc:
        raise self.retry(exc=exc, countdown=2 ** self.request.retries)


@celery_app.task
def refresh_popular_searches():
    popular = ["iPhone 15 Pro", "Samsung Galaxy S24", "MacBook Pro", "PlayStation 5", "AirPods Pro"]
    for query in popular:
        background_search.delay(query)
