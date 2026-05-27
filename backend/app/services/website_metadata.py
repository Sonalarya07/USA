from urllib.parse import urlparse
from typing import Optional
import structlog

from ..models.schemas import WebsiteMetadataResponse
from ..seed_data.websites import SEED_WEBSITES

log = structlog.get_logger()

DEFAULT_METADATA = WebsiteMetadataResponse(
    domain="unknown",
    website_name="Unknown Store",
    rating=2.5,
    trust_level="Unknown",
)

IN_MEMORY_CACHE: dict[str, WebsiteMetadataResponse] = {}
_loaded = False


def _build_cache():
    global _loaded
    if _loaded:
        return
    for site in SEED_WEBSITES:
        IN_MEMORY_CACHE[site["domain"]] = WebsiteMetadataResponse(
            domain=site["domain"],
            website_name=site["website_name"],
            rating=site["rating"],
            trust_level=site["trust_level"],
            logo_url=site.get("logo_url"),
            category=site.get("category"),
        )
    _loaded = True
    log.info("website_cache_loaded", count=len(IN_MEMORY_CACHE))


def extract_domain(url: str) -> str:
    try:
        hostname = urlparse(url).hostname or ""
        return hostname.removeprefix("www.").lower()
    except Exception:
        return ""


async def get_website_metadata(url: str) -> WebsiteMetadataResponse:
    _build_cache()
    domain = extract_domain(url)
    if not domain:
        return DEFAULT_METADATA

    # Check in-memory cache first (instant, no I/O)
    cached = IN_MEMORY_CACHE.get(domain)
    if cached:
        return cached

    # Try Redis cache
    try:
        from ..core.redis_client import cache_get
        redis_val = await cache_get(f"website:{domain}")
        if redis_val:
            import json
            data = json.loads(redis_val)
            meta = WebsiteMetadataResponse(**data)
            IN_MEMORY_CACHE[domain] = meta
            return meta
    except Exception:
        pass

    # Try database
    try:
        from ..core.database import AsyncSessionLocal
        from ..models.product import WebsiteMetadata
        from sqlalchemy import select
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(WebsiteMetadata).where(WebsiteMetadata.domain == domain)
            )
            row = result.scalar_one_or_none()
            if row:
                meta = WebsiteMetadataResponse(
                    domain=row.domain,
                    website_name=row.website_name,
                    rating=row.rating,
                    trust_level=row.trust_level,
                    logo_url=row.logo_url,
                    category=row.category,
                )
                IN_MEMORY_CACHE[domain] = meta
                # Write to Redis
                try:
                    from ..core.redis_client import cache_set
                    await cache_set(f"website:{domain}", meta.model_dump_json(), ttl=3600)
                except Exception:
                    pass
                return meta
    except Exception:
        pass

    return DEFAULT_METADATA


async def enrich_product_with_website(product) -> None:
    url = product.url if hasattr(product, "url") else getattr(product, "url", "")
    meta = await get_website_metadata(url)
    product.website_rating = meta
