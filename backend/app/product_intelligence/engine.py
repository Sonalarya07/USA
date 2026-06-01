import structlog
from typing import List, Dict, Any, Optional
from .models import (
    ProductSpecifications, ExtractionRequest, NormalizationRequest,
    ProductMatchRequest, IntelligenceAnalysisRequest, IntelligenceAnalysisResponse,
    GroupedSearchResult, SmartComparison, MismatchWarning,
    SimilarProductRecommendation,
)
from .extractor import extraction_service
from .normalizer import normalization_service
from .matcher import matching_service
from .grouper import grouping_service
from .similar import similar_product_service
from .comparator import comparison_service
from .mismatcher import mismatch_service

log = structlog.get_logger()


class ProductIntelligenceEngine:

    async def extract_specs(
        self,
        title: str,
        description: Optional[str] = None,
        category: Optional[str] = None,
    ) -> ProductSpecifications:
        return await extraction_service.extract(title, description, category)

    async def normalize_product(
        self,
        title: str,
        brand: Optional[str] = None,
        model: Optional[str] = None,
        category: Optional[str] = None,
    ) -> dict:
        specs = await extraction_service.extract(title, category=category)
        if brand:
            specs.brand = brand
        if model:
            specs.model = model
        normalized = normalization_service.normalize(title, specs)
        return normalized.model_dump()

    async def match_products(
        self,
        title_a: str,
        specs_a: ProductSpecifications,
        title_b: str,
        specs_b: ProductSpecifications,
    ) -> dict:
        req = ProductMatchRequest(
            title_a=title_a,
            specs_a=specs_a,
            title_b=title_b,
            specs_b=specs_b,
        )
        result = await matching_service.match(req)
        return result.model_dump()

    async def analyze(
        self,
        query: str,
        products: List[Dict[str, Any]],
    ) -> IntelligenceAnalysisResponse:
        if not products:
            return IntelligenceAnalysisResponse(
                query=query,
                grouped_results=GroupedSearchResult(query=query),
            )

        grouped_results = await grouping_service.group_products(query, products)

        mismatch_warnings = await mismatch_service.detect_all(query, products)

        exact_products = []
        for group in grouped_results.exact_matches:
            exact_products.extend(group.products)

        smart_comparison = None
        if exact_products:
            smart_comparison = await comparison_service.compare(exact_products)

        query_specs = await extraction_service.extract(query)
        recommendations = await similar_product_service.find_similar_from_pool(
            target_specs=query_specs,
            target_price=None,
            product_pool=products,
            max_results=5,
        )

        return IntelligenceAnalysisResponse(
            query=query,
            grouped_results=grouped_results,
            smart_comparison=smart_comparison,
            mismatch_warnings=mismatch_warnings,
            recommendations=recommendations,
            total_products_analyzed=len(products),
        )

    async def get_recommendations(
        self,
        product_title: str,
        specifications: ProductSpecifications,
        all_products: List[Dict[str, Any]],
        max_results: int = 5,
    ) -> List[SimilarProductRecommendation]:
        return await similar_product_service.find_similar(
            product_title=product_title,
            specifications=specifications,
            all_products=all_products,
            max_results=max_results,
        )

    async def compare_products(
        self,
        products: List[Dict[str, Any]],
    ) -> Optional[SmartComparison]:
        return await comparison_service.compare(products)


product_intelligence_engine = ProductIntelligenceEngine()
