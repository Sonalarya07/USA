from fastapi import APIRouter, Query
from typing import List
import structlog

from ...models.schemas import WebsiteMetadataResponse
from ...services.website_metadata import get_website_metadata, extract_domain
from ...seed_data.websites import SEED_WEBSITES

log = structlog.get_logger()
router = APIRouter(prefix="/website-ratings", tags=["website-ratings"])


@router.get("", response_model=List[WebsiteMetadataResponse])
async def list_website_ratings(
    category: str = Query(None, description="Filter by category"),
    min_rating: float = Query(None, ge=0, le=5),
):
    results = []
    for site in SEED_WEBSITES:
        if category and site.get("category") != category:
            continue
        if min_rating is not None and site["rating"] < min_rating:
            continue
        results.append(WebsiteMetadataResponse(
            domain=site["domain"],
            website_name=site["website_name"],
            rating=site["rating"],
            trust_level=site["trust_level"],
            logo_url=site.get("logo_url"),
            category=site.get("category"),
        ))
    return results


@router.get("/lookup", response_model=WebsiteMetadataResponse)
async def lookup_website_rating(url: str = Query(..., description="Full product URL to look up")):
    meta = await get_website_metadata(url)
    return meta
