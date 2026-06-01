import structlog
from typing import List, Tuple, Optional
from .models import (
    ProductSpecifications, MatchResult, ProductMatchRequest, NormalizedProduct
)

log = structlog.get_logger()

MATCH_WEIGHTS = {
    "brand": 25,
    "model": 25,
    "storage": 15,
    "ram": 10,
    "color": 10,
    "condition": 10,
    "variant": 5,
}

CRITICAL_FIELDS = ["brand", "model", "storage"]


class ProductMatchingService:

    async def match(
        self,
        req: ProductMatchRequest,
    ) -> MatchResult:
        return self._compare_specs(req.specs_a, req.specs_b)

    async def match_specs(
        self,
        specs_a: ProductSpecifications,
        specs_b: ProductSpecifications,
    ) -> MatchResult:
        return self._compare_specs(specs_a, specs_b)

    async def match_normalized(
        self,
        a: NormalizedProduct,
        b: NormalizedProduct,
    ) -> MatchResult:
        return self._compare_normalized(a, b)

    async def batch_match(
        self,
        target: ProductSpecifications,
        candidates: List[ProductSpecifications],
        threshold: float = 70.0,
    ) -> List[Tuple[int, MatchResult]]:
        results = []
        for i, candidate in enumerate(candidates):
            result = self._compare_specs(target, candidate)
            if result.confidence >= threshold:
                results.append((i, result))
        return sorted(results, key=lambda x: x[1].confidence, reverse=True)

    def _compare_specs(self, a: ProductSpecifications, b: ProductSpecifications) -> MatchResult:
        total_weight = 0
        matched_weight = 0
        matching_fields = []
        differing_fields = []

        fields = ["brand", "model", "storage", "ram", "color", "condition", "variant"]
        for field in fields:
            weight = MATCH_WEIGHTS.get(field, 0)
            if weight == 0:
                continue

            val_a = getattr(a, field, None)
            val_b = getattr(b, field, None)

            if not val_a and not val_b:
                continue

            total_weight += weight

            if val_a and val_b and self._values_match(val_a, val_b):
                matched_weight += weight
                matching_fields.append(field)
            else:
                differing_fields.append(field)

        if total_weight == 0:
            return MatchResult(
                same_product=False,
                confidence=0.0,
                reason="No comparable fields found",
                matching_fields=[],
                differing_fields=[],
            )

        confidence = (matched_weight / total_weight) * 100.0

        for field in CRITICAL_FIELDS:
            val_a = getattr(a, field, None)
            val_b = getattr(b, field, None)
            if val_a and val_b and not self._values_match(val_a, val_b):
                if field == "storage":
                    return MatchResult(
                        same_product=False,
                        confidence=confidence,
                        reason=f"Different storage variant",
                        matching_fields=matching_fields,
                        differing_fields=differing_fields,
                    )
                if field in ("brand", "model"):
                    return MatchResult(
                        same_product=False,
                        confidence=min(confidence, 30.0),
                        reason=f"Different {field}",
                        matching_fields=matching_fields,
                        differing_fields=differing_fields,
                    )

        if confidence >= 80.0:
            return MatchResult(
                same_product=True,
                confidence=round(confidence, 1),
                reason="Products match",
                matching_fields=matching_fields,
                differing_fields=differing_fields,
            )
        else:
            return MatchResult(
                same_product=False,
                confidence=round(confidence, 1),
                reason="Insufficient field overlap",
                matching_fields=matching_fields,
                differing_fields=differing_fields,
            )

    def _compare_normalized(self, a: NormalizedProduct, b: NormalizedProduct) -> MatchResult:
        if a.normalized_hash == b.normalized_hash:
            return MatchResult(
                same_product=True,
                confidence=99.0,
                reason="Normalized hash match",
                matching_fields=["all"],
                differing_fields=[],
            )

        matching_fields = []
        differing_fields = []

        for field in ["brand", "model", "storage", "ram", "color", "condition"]:
            va = getattr(a, field, None)
            vb = getattr(b, field, None)
            if va and vb and va.lower() == vb.lower():
                matching_fields.append(field)
            elif va or vb:
                differing_fields.append(field)

        differing_fields.append("variant" if a.variant != b.variant else "")
        differing_fields = [f for f in differing_fields if f]

        if a.storage and b.storage and a.storage != b.storage:
            return MatchResult(
                same_product=False,
                confidence=50.0,
                reason="Different storage variant",
                matching_fields=matching_fields,
                differing_fields=differing_fields,
            )

        if a.brand and b.brand and a.brand != b.brand:
            return MatchResult(
                same_product=False,
                confidence=10.0,
                reason="Different brand",
                matching_fields=[],
                differing_fields=["brand"],
            )

        matched = len(matching_fields)
        total = matched + len([f for f in differing_fields if f])
        if total == 0:
            return MatchResult(same_product=False, confidence=0.0, reason="No comparable fields")

        confidence = (matched / total) * 100.0 if total > 0 else 0

        return MatchResult(
            same_product=confidence >= 80.0,
            confidence=round(confidence, 1),
            reason="Products match" if confidence >= 80.0 else "Insufficient overlap",
            matching_fields=matching_fields,
            differing_fields=differing_fields,
        )

    def _values_match(self, a: str, b: str) -> bool:
        return a.lower().strip() == b.lower().strip()


matching_service = ProductMatchingService()
