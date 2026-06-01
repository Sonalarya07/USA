from fastapi import APIRouter, HTTPException
import structlog
from typing import List, Dict, Any

from ...product_intelligence.models import (
    ExtractionRequest, NormalizationRequest, ProductMatchRequest,
    IntelligenceAnalysisRequest, IntelligenceAnalysisResponse,
    SimilarProductRequest, SimilarProductRecommendation,
    SmartComparison,
)
from ...product_intelligence.engine import product_intelligence_engine as engine

log = structlog.get_logger()
router = APIRouter(prefix="/product-intelligence", tags=["product-intelligence"])


@router.post("/extract")
async def extract_specifications(req: ExtractionRequest):
    try:
        specs = await engine.extract_specs(req.title, req.description, req.category)
        return specs.model_dump()
    except Exception as e:
        log.error("extraction_failed", title=req.title, error=str(e))
        raise HTTPException(status_code=500, detail=f"Extraction failed: {str(e)}")


@router.post("/normalize")
async def normalize_product(req: NormalizationRequest):
    try:
        result = await engine.normalize_product(
            req.title, req.brand, req.model, req.category
        )
        return result
    except Exception as e:
        log.error("normalization_failed", title=req.title, error=str(e))
        raise HTTPException(status_code=500, detail=f"Normalization failed: {str(e)}")


@router.post("/match")
async def match_products(req: ProductMatchRequest):
    try:
        result = await engine.match_products(
            req.title_a, req.specs_a, req.title_b, req.specs_b
        )
        return result
    except Exception as e:
        log.error("matching_failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"Matching failed: {str(e)}")


@router.post("/analyze", response_model=IntelligenceAnalysisResponse)
async def analyze_products(req: IntelligenceAnalysisRequest):
    try:
        result = await engine.analyze(req.query, req.products)
        return result
    except Exception as e:
        log.error("analysis_failed", query=req.query, error=str(e))
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.post("/similar")
async def find_similar_products(req: SimilarProductRequest):
    try:
        recommendations = await engine.get_recommendations(
            req.product_title, req.specifications, req.all_products
        )
        return {"recommendations": [r.model_dump() for r in recommendations]}
    except Exception as e:
        log.error("similar_products_failed", title=req.product_title, error=str(e))
        raise HTTPException(status_code=500, detail=f"Similar products search failed: {str(e)}")


@router.post("/compare")
async def compare_products(products: List[Dict[str, Any]]):
    try:
        result = await engine.compare_products(products)
        if not result:
            raise HTTPException(status_code=400, detail="No products to compare")
        return result.model_dump()
    except HTTPException:
        raise
    except Exception as e:
        log.error("comparison_failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"Comparison failed: {str(e)}")
