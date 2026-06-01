import structlog
from typing import List, Dict, Any
from .models import MismatchWarning
from .extractor import extraction_service
from .matcher import matching_service

log = structlog.get_logger()


class MismatchDetectionService:

    async def detect_all(
        self,
        query: str,
        products: List[Dict[str, Any]],
    ) -> List[MismatchWarning]:
        query_specs = await extraction_service.extract(query)
        results_by_type: Dict[str, MismatchWarning] = {}
        seen_titles = set()

        for product in products:
            title = product.get("title", "")
            if title in seen_titles:
                continue
            seen_titles.add(title)

            specs = await extraction_service.extract(title)
            match = await matching_service.match_specs(query_specs, specs)

            if not match.same_product:
                warning = self._create_warning(query, title, match, query_specs, specs)
                key = f"{warning.mismatch_type}:{warning.result_value}"
                if key not in results_by_type:
                    results_by_type[key] = warning

        return list(results_by_type.values())

    def _create_warning(
        self,
        query: str,
        title: str,
        match,
        query_specs,
        product_specs,
    ) -> MismatchWarning:
        for field in match.differing_fields:
            qv = getattr(query_specs, field, None)
            pv = getattr(product_specs, field, None)
            if qv and pv:
                reason = self._build_reason(field, qv, pv)
                return MismatchWarning(
                    has_mismatch=True,
                    user_query=query,
                    result_title=title,
                    reason=reason,
                    mismatch_type=field,
                    user_value=qv,
                    result_value=pv,
                )

        return MismatchWarning(
            has_mismatch=True,
            user_query=query,
            result_title=title,
            reason=match.reason or "Product mismatch detected",
            mismatch_type="general",
        )

    def _build_reason(self, field: str, query_val: str, product_val: str) -> str:
        reasons = {
            "storage": f"Storage variant mismatch: searched for {query_val}, got {product_val}",
            "ram": f"RAM mismatch: searched for {query_val}, got {product_val}",
            "color": f"Color mismatch: searched for {query_val}, got {product_val}",
            "condition": f"Condition mismatch: searched for {query_val}, got {product_val}",
            "variant": f"Variant mismatch: searched for {query_val}, got {product_val}",
            "brand": f"Brand mismatch: searched for {query_val}, got {product_val}",
            "model": f"Model mismatch: searched for {query_val}, got {product_val}",
        }
        return reasons.get(field, f"{field} mismatch: {query_val} vs {product_val}")


mismatch_service = MismatchDetectionService()
