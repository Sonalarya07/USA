import uuid
import structlog
from typing import List, Dict, Any, Optional
from .models import (
    ProductSpecifications, ProductGroup, GroupType, GroupedSearchResult,
    MatchResult, MismatchWarning,
)
from .extractor import extraction_service
from .normalizer import normalization_service
from .matcher import matching_service

log = structlog.get_logger()


class ProductGroupingService:

    async def group_products(
        self,
        query: str,
        products: List[Dict[str, Any]],
    ) -> GroupedSearchResult:
        if not products:
            return GroupedSearchResult(query=query)

        extracted_specs = []
        normalized_products = []

        for p in products:
            title = p.get("title", "")
            desc = p.get("description") or " ".join(p.get("specifications", {}).values()) if p.get("specifications") else None
            specs = await extraction_service.extract(title, desc)
            normalized = normalization_service.normalize(title, specs)
            extracted_specs.append(specs)
            normalized_products.append(normalized)

        groups: Dict[str, List[Dict[str, Any]]] = {}
        group_type_map: Dict[str, GroupType] = {}
        group_specs: Dict[str, ProductSpecifications] = {}
        assigned: Dict[int, str] = {}

        for i, (product, specs_n) in enumerate(zip(products, extracted_specs)):
            if i in assigned:
                continue

            group_id = str(uuid.uuid4())
            groups[group_id] = [product]
            group_type_map[group_id] = GroupType.exact_match
            group_specs[group_id] = specs_n
            assigned[i] = group_id

            for j in range(i + 1, len(products)):
                if j in assigned:
                    continue
                match = await matching_service.match_specs(specs_n, extracted_specs[j])
                if match.same_product:
                    groups[group_id].append(products[j])
                    assigned[j] = group_id
                else:
                    variant_match = self._is_variant_match(specs_n, extracted_specs[j])
                    if variant_match:
                        gid = str(uuid.uuid4())
                        groups[gid] = [products[j]]
                        group_type_map[gid] = GroupType.different_variant
                        group_specs[gid] = extracted_specs[j]
                        assigned[j] = gid

        # Assign remaining unassigned as similar products
        for i, (product, specs_n) in enumerate(zip(products, extracted_specs)):
            if i in assigned:
                continue
            gid = str(uuid.uuid4())
            groups[gid] = [product]
            group_type_map[gid] = GroupType.similar_product
            group_specs[gid] = specs_n
            assigned[i] = gid

        result = GroupedSearchResult(query=query)

        for gid, members in groups.items():
            gtype = group_type_map[gid]
            specs = group_specs[gid]

            prices = [p.get("price") for p in members if p.get("price") is not None]
            label = self._build_group_label(specs, members)

            group = ProductGroup(
                group_id=gid,
                group_type=gtype,
                label=label,
                products=members,
                count=len(members),
                min_price=min(prices) if prices else None,
                max_price=max(prices) if prices else None,
            )

            if gtype == GroupType.exact_match:
                result.exact_matches.append(group)
            elif gtype == GroupType.different_variant:
                result.different_variants.append(group)
            else:
                result.similar_products.append(group)

        result.exact_matches.sort(key=lambda g: g.count, reverse=True)
        result.different_variants.sort(key=lambda g: g.count, reverse=True)

        return result

    def _is_variant_match(self, a: ProductSpecifications, b: ProductSpecifications) -> bool:
        if not a.brand or not b.brand:
            return False
        if a.brand.lower() != b.brand.lower():
            return False
        if not a.model or not b.model:
            return False
        if a.model.lower() != b.model.lower():
            return False
        if a.storage and b.storage and a.storage != b.storage:
            return True
        if a.variant and b.variant and a.variant != b.variant:
            return True
        return False

    def _build_group_label(self, specs: ProductSpecifications, members: List[Dict[str, Any]]) -> str:
        parts = []
        if specs.brand:
            parts.append(specs.brand)
        if specs.model:
            parts.append(specs.model)
        if specs.storage:
            parts.append(specs.storage)
        if specs.variant and specs.variant != "Standard":
            parts.append(specs.variant)
        if specs.color:
            parts.append(specs.color)
        if specs.condition != "New":
            parts.append(specs.condition)
        if parts:
            return " ".join(parts)
        return members[0].get("title", "Unknown Product") if members else "Unknown Product"

    async def detect_mismatches(
        self,
        query: str,
        products: List[Dict[str, Any]],
    ) -> List[MismatchWarning]:
        query_specs = await extraction_service.extract(query)
        warnings = []

        for product in products:
            title = product.get("title", "")
            specs = await extraction_service.extract(title)
            match = await matching_service.match_specs(query_specs, specs)

            if not match.same_product and match.differing_fields:
                for field in match.differing_fields:
                    query_val = getattr(query_specs, field, None)
                    product_val = getattr(specs, field, None)
                    if query_val and product_val:
                        warning = MismatchWarning(
                            has_mismatch=True,
                            user_query=query,
                            result_title=title,
                            reason=match.reason or f"{field} mismatch",
                            mismatch_type=field,
                            user_value=query_val,
                            result_value=product_val,
                        )
                        warnings.append(warning)
                        break
                else:
                    warnings.append(MismatchWarning(
                        has_mismatch=True,
                        user_query=query,
                        result_title=title,
                        reason=match.reason or "Product mismatch",
                        mismatch_type="general",
                    ))

        return warnings


grouping_service = ProductGroupingService()
