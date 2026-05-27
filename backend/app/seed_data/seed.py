"""
Seed script: populate website_metadata table from seed data.
Run: python -m app.seed_data.seed
"""
import asyncio
import uuid
from datetime import datetime, timezone

from ..core.database import AsyncSessionLocal, init_db
from ..models.product import WebsiteMetadata
from .websites import SEED_WEBSITES


async def seed_websites():
    await init_db()
    async with AsyncSessionLocal() as session:
        for site in SEED_WEBSITES:
            existing = await session.get(WebsiteMetadata, site["domain"])
            if not existing:
                session.add(WebsiteMetadata(
                    id=str(uuid.uuid4()),
                    domain=site["domain"],
                    website_name=site["website_name"],
                    rating=site["rating"],
                    trust_level=site["trust_level"],
                    logo_url=site.get("logo_url"),
                    category=site.get("category"),
                    last_updated=datetime.now(timezone.utc),
                ))
        await session.commit()
        print(f"Seeded {len(SEED_WEBSITES)} websites")


if __name__ == "__main__":
    asyncio.run(seed_websites())
