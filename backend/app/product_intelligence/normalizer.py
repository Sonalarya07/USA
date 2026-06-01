import re
import hashlib
import unicodedata
from typing import Optional
import structlog
from .models import (
    ProductSpecifications, NormalizedProduct, NormalizationRequest
)

log = structlog.get_logger()

STOP_WORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "up", "about", "into", "over", "after",
    "free", "fast", "shipping", "delivery", "best", "price", "buy", "online",
    "shop", "sale", "offer", "deal", "discount", "save", "extra", "off",
    "new", "latest", "original", "genuine", "authentic", "official",
    "cash", "on", "delivery", "cod", "emi", "exchange", "available",
    "only", "limited", "stock", "sale", "clearance", "store",
}

UNIT_NORMALIZATION = {
    "gb": "GB", "tb": "TB", "mb": "MB", "hz": "Hz", "ghz": "GHz",
    "inch": "Inch", "inches": "Inch",
}


class ProductNormalizationService:

    def normalize(self, title: str, specs: ProductSpecifications) -> NormalizedProduct:
        normalized = self._clean_title(title)
        normalized = self._remove_stop_words(normalized)
        normalized = self._normalize_units(normalized)
        normalized = self._normalize_brand_model(normalized, specs)
        normalized = self._normalize_variant(normalized, specs)
        normalized = self._sort_tokens(normalized)

        hash_input = self._build_hash_input(specs)
        normalized_hash = hashlib.sha256(hash_input.encode()).hexdigest()[:16]
        canonical_id = self._build_canonical_id(specs)

        return NormalizedProduct(
            canonical_id=canonical_id,
            title=specs.raw_title or title,
            brand=specs.brand or "",
            model=specs.model or "",
            storage=specs.storage,
            ram=specs.ram,
            processor=specs.processor,
            color=specs.color,
            condition=specs.condition,
            variant=specs.variant or "Standard",
            category=specs.category,
            normalized_title=normalized,
            normalized_hash=normalized_hash,
        )

    def _clean_title(self, title: str) -> str:
        title = unicodedata.normalize("NFKD", title)
        title = re.sub(r'[^\w\s\-\.]', ' ', title)
        title = re.sub(r'\s+', ' ', title).strip()
        return title.lower()

    def _remove_stop_words(self, title: str) -> str:
        tokens = title.split()
        tokens = [t for t in tokens if t not in STOP_WORDS]
        return " ".join(tokens)

    def _normalize_units(self, title: str) -> str:
        def replace_unit(match):
            num = match.group(1)
            unit = match.group(2).lower()
            normalized = UNIT_NORMALIZATION.get(unit, unit.upper())
            return f"{num}{normalized}"
        title = re.sub(r'(\d+)\s*(gb|tb|mb|hz|ghz|inch|inches)\b', replace_unit, title, flags=re.IGNORECASE)
        return title

    def _normalize_brand_model(self, title: str, specs: ProductSpecifications) -> str:
        if specs.brand:
            brand_lower = specs.brand.lower()
            title = re.sub(r'\b' + re.escape(brand_lower) + r'\b', specs.brand.lower(), title, flags=re.IGNORECASE)
        return title

    def _normalize_variant(self, title: str, specs: ProductSpecifications) -> str:
        if specs.variant and specs.variant != "Standard":
            variant_lower = specs.variant.lower()
            title = re.sub(r'\b' + re.escape(variant_lower) + r'\b', specs.variant.lower(), title, flags=re.IGNORECASE)
        return title

    def _sort_tokens(self, title: str) -> str:
        tokens = title.split()
        tokens = sorted(set(tokens))
        return " ".join(tokens)

    def _build_hash_input(self, specs: ProductSpecifications) -> str:
        parts = [
            specs.brand or "",
            specs.model or "",
            specs.storage or "",
            specs.ram or "",
            specs.processor or "",
            specs.color or "",
            specs.condition,
            specs.variant or "",
        ]
        return "|".join(p.lower().strip() for p in parts)

    def _build_canonical_id(self, specs: ProductSpecifications) -> str:
        parts = [
            specs.brand or "",
            specs.model or "",
            specs.storage or "",
        ]
        return hashlib.md5("|".join(p.lower().strip() for p in parts).encode()).hexdigest()[:12]


normalization_service = ProductNormalizationService()
