import asyncio
import sys
from typing import List, Optional
import structlog

from ..models.schemas import ProductCreate, StoreEnum

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

log = structlog.get_logger()
_manager_instance = None


class ScraperManager:

    async def search_all(
        self,
        query: str,
        stores: Optional[List[StoreEnum]] = None,
    ) -> List[ProductCreate]:

        from .universal import universal_search

        # Attempt 1: full query
        try:
            products = await universal_search(query, headless=False)
            if products:
                return products
        except Exception as e:
            log.warning("universal_search_failed", error=str(e))

        # Attempt 2: simplified query (remove special chars, retry)
        import re
        simple_query = re.sub(r'[^\w\s]', ' ', query).strip()
        if simple_query != query:
            log.info("retrying_with_simple_query", query=simple_query)
            try:
                products = await universal_search(simple_query, headless=False)
                if products:
                    return products
            except Exception as e:
                log.warning("simple_query_failed", error=str(e))

        # Fallback: demo data
        log.warning("using_demo_data", query=query)
        from .demo import get_demo_products
        return get_demo_products(query)


def get_scraper_manager() -> ScraperManager:
    global _manager_instance
    if _manager_instance is None:
        _manager_instance = ScraperManager()
    return _manager_instance
