import structlog
from typing import List, Dict, Any, Optional
from .models import (
    ProductSpecifications, ComparisonEntry, SmartComparison
)
from .extractor import extraction_service

log = structlog.get_logger()


class SmartComparisonService:

    async def compare(
        self,
        products: List[Dict[str, Any]],
        product_specs: Optional[ProductSpecifications] = None,
    ) -> Optional[SmartComparison]:
        if not products:
            return None

        first_title = products[0].get("title", "Unknown Product")
        if not product_specs:
            product_specs = await extraction_service.extract(first_title)

        entries = []
        for product in products:
            website = product.get("store", "unknown")
            entry = ComparisonEntry(
                website=website,
                price=product.get("price"),
                original_price=product.get("original_price"),
                discount_percent=product.get("discount_percent"),
                rating=product.get("rating"),
                website_rating=product.get("website_rating", {}).get("rating") if isinstance(product.get("website_rating"), dict) else None,
                trust_level=product.get("website_rating", {}).get("trust_level", "Unknown") if isinstance(product.get("website_rating"), dict) else "Unknown",
                availability=product.get("availability"),
                delivery_date=product.get("delivery_date"),
                free_shipping=product.get("free_shipping", False),
                url=product.get("url", ""),
                product_id=product.get("id", ""),
            )
            entries.append(entry)

        priced_entries = [e for e in entries if e.price is not None]
        best_entry = None
        savings = None

        if priced_entries:
            priced_entries.sort(key=lambda e: e.price)
            best_entry = priced_entries[0]

            if len(priced_entries) > 1:
                next_best = priced_entries[1]
                savings = round(next_best.price - best_entry.price, 2)

                for e in priced_entries[2:]:
                    diff = round(e.price - best_entry.price, 2)
                    if diff < savings:
                        savings = diff

        price_range = None
        if len(priced_entries) >= 2:
            min_p = min(e.price for e in priced_entries)
            max_p = max(e.price for e in priced_entries)
            price_range = f"₹{min_p:,.0f} - ₹{max_p:,.0f}"

        return SmartComparison(
            product_title=first_title,
            specifications=product_specs,
            entries=entries,
            best_price_website=best_entry.website if best_entry else None,
            best_price=best_entry.price if best_entry else None,
            savings=savings,
            price_range=price_range,
        )


comparison_service = SmartComparisonService()
