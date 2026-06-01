import structlog
from typing import List, Dict, Any, Optional
from .models import (
    ProductSpecifications, SimilarProductRecommendation, SimilarProductRequest
)
from .extractor import extraction_service

log = structlog.get_logger()


class SimilarProductService:

    PRICE_BAND_FACTOR = 0.5

    CATEGORY_SIMILARITY_MAP = {
        "electronics": ["electronics", "general"],
        "fashion": ["fashion", "general"],
        "appliances": ["appliances", "general"],
        "general": ["general"],
    }

    async def find_similar(
        self,
        req: SimilarProductRequest,
        max_results: int = 5,
    ) -> List[SimilarProductRecommendation]:
        target_specs = req.specifications
        recommendations = []

        for product in req.all_products:
            title = product.get("title", "")
            if title.lower() == req.product_title.lower():
                continue

            product_specs = await extraction_service.extract(
                title,
                category=target_specs.category,
            )

            score = self._compute_similarity(target_specs, product_specs, product)
            if score > 30:
                match_reason = self._get_match_reason(target_specs, product_specs, score)
                recommendations.append(SimilarProductRecommendation(
                    product=product,
                    similarity_score=round(score, 1),
                    match_reason=match_reason,
                ))

        recommendations.sort(key=lambda r: r.similarity_score, reverse=True)
        return recommendations[:max_results]

    async def find_similar_from_pool(
        self,
        target_specs: ProductSpecifications,
        target_price: Optional[float],
        product_pool: List[Dict[str, Any]],
        max_results: int = 5,
    ) -> List[SimilarProductRecommendation]:
        recommendations = []

        for product in product_pool:
            title = product.get("title", "")
            product_specs = await extraction_service.extract(title)

            score = self._compute_similarity_with_price(
                target_specs, target_price, product_specs, product
            )
            if score > 30:
                match_reason = self._get_match_reason(target_specs, product_specs, score)
                recommendations.append(SimilarProductRecommendation(
                    product=product,
                    similarity_score=round(score, 1),
                    match_reason=match_reason,
                ))

        recommendations.sort(key=lambda r: r.similarity_score, reverse=True)
        return recommendations[:max_results]

    def _compute_similarity(
        self,
        target: ProductSpecifications,
        candidate: ProductSpecifications,
        product: Dict[str, Any],
    ) -> float:
        score = 0.0
        max_score = 100.0

        if target.category == candidate.category:
            score += 20.0
        elif candidate.category in self.CATEGORY_SIMILARITY_MAP.get(target.category, []):
            score += 10.0

        if target.brand and candidate.brand:
            if target.brand.lower() == candidate.brand.lower():
                score += 15.0
            else:
                score += 5.0

        if target.model and candidate.model:
            if target.model.lower() == candidate.model.lower():
                score += 20.0
            elif self._model_family_match(target.model, candidate.model):
                score += 12.0

        price = product.get("price")
        if price is not None:
            score += 5.0

        rating = product.get("rating")
        if rating and rating >= 4.0:
            score += 5.0

        review_count = product.get("review_count", 0)
        if review_count and review_count > 100:
            score += 5.0

        target_price = None
        if "price" in locals() and price:
            target_price = price

        return min(score, max_score)

    def _compute_similarity_with_price(
        self,
        target: ProductSpecifications,
        target_price: Optional[float],
        candidate: ProductSpecifications,
        product: Dict[str, Any],
    ) -> float:
        score = self._compute_similarity(target, candidate, product)

        candidate_price = product.get("price")
        if target_price and candidate_price and target_price > 0:
            price_ratio = abs(candidate_price - target_price) / target_price
            if price_ratio <= self.PRICE_BAND_FACTOR:
                score += 15.0 * (1 - price_ratio / self.PRICE_BAND_FACTOR)
            else:
                score -= 10.0

        return max(0.0, min(100.0, score))

    def _model_family_match(self, model_a: str, model_b: str) -> bool:
        a_lower = model_a.lower()
        b_lower = model_b.lower()

        families = ["iphone", "galaxy", "pixel", "oneplus", "mi", "redmi",
                     "macbook", "ipad", "thinkpad", "xps", "inspiron"]
        for family in families:
            if family in a_lower and family in b_lower:
                return True
        return False

    def _get_match_reason(self, target: ProductSpecifications, candidate: ProductSpecifications, score: float) -> str:
        if score >= 70:
            return "Strong match in same category"
        elif score >= 50:
            return "Similar product in same category"
        elif score >= 30:
            related = []
            if target.category == candidate.category:
                related.append(f"Same category ({target.category})")
            if target.brand and candidate.brand and target.brand.lower() == candidate.brand.lower():
                related.append(f"Same brand ({target.brand})")
            if related:
                return ", ".join(related)
            return "Related product"
        return ""


similar_product_service = SimilarProductService()
