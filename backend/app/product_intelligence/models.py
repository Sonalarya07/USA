from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any, Literal
from datetime import datetime
from enum import Enum


class CategoryEnum(str, Enum):
    electronics = "electronics"
    fashion = "fashion"
    appliances = "appliances"
    general = "general"


class ConditionEnum(str, Enum):
    new = "New"
    refurbished = "Refurbished"
    used = "Used"
    open_box = "Open Box"
    international = "International Version"
    unknown = "Unknown"


class ProductSpecifications(BaseModel):
    brand: Optional[str] = None
    model: Optional[str] = None
    storage: Optional[str] = None
    ram: Optional[str] = None
    processor: Optional[str] = None
    color: Optional[str] = None
    condition: str = "New"
    variant: Optional[str] = None
    category: str = "general"

    # Fashion
    size: Optional[str] = None
    gender: Optional[str] = None
    material: Optional[str] = None

    # Appliances
    capacity: Optional[str] = None
    power: Optional[str] = None

    raw_title: str = ""
    confidence: float = 0.0


class NormalizedProduct(BaseModel):
    canonical_id: str
    title: str
    brand: str
    model: str
    storage: Optional[str] = None
    ram: Optional[str] = None
    processor: Optional[str] = None
    color: Optional[str] = None
    condition: str = "New"
    variant: str = "Standard"
    category: str = "general"
    normalized_title: str
    normalized_hash: str


class MatchResult(BaseModel):
    same_product: bool
    confidence: float = 0.0
    reason: Optional[str] = None
    matching_fields: List[str] = []
    differing_fields: List[str] = []


class ProductMatchRequest(BaseModel):
    title_a: str
    specs_a: ProductSpecifications
    title_b: str
    specs_b: ProductSpecifications


class GroupType(str, Enum):
    exact_match = "exact_match"
    similar_product = "similar_product"
    different_variant = "different_variant"


class ProductGroup(BaseModel):
    group_id: str
    group_type: GroupType
    label: str
    products: List[Dict[str, Any]]
    count: int = 0
    min_price: Optional[float] = None
    max_price: Optional[float] = None


class GroupedSearchResult(BaseModel):
    query: str
    exact_matches: List[ProductGroup] = []
    different_variants: List[ProductGroup] = []
    similar_products: List[ProductGroup] = []
    ungrouped: List[Dict[str, Any]] = []


class ComparisonEntry(BaseModel):
    website: str
    price: Optional[float] = None
    original_price: Optional[float] = None
    discount_percent: Optional[float] = None
    rating: Optional[float] = None
    website_rating: Optional[float] = None
    trust_level: str = "Unknown"
    availability: Optional[str] = None
    delivery_date: Optional[str] = None
    free_shipping: bool = False
    url: str
    product_id: str


class SmartComparison(BaseModel):
    product_title: str
    specifications: ProductSpecifications
    entries: List[ComparisonEntry]
    best_price_website: Optional[str] = None
    best_price: Optional[float] = None
    savings: Optional[float] = None
    price_range: Optional[str] = None


class MismatchWarning(BaseModel):
    has_mismatch: bool
    user_query: str
    result_title: str
    reason: str
    mismatch_type: str
    user_value: Optional[str] = None
    result_value: Optional[str] = None


class SimilarProductRecommendation(BaseModel):
    product: Dict[str, Any]
    similarity_score: float = 0.0
    match_reason: str = ""


class SimilarProductRequest(BaseModel):
    product_title: str
    specifications: ProductSpecifications
    all_products: List[Dict[str, Any]] = []


class ExtractionRequest(BaseModel):
    title: str
    description: Optional[str] = None
    category: Optional[str] = None


class NormalizationRequest(BaseModel):
    title: str
    brand: Optional[str] = None
    model: Optional[str] = None
    category: Optional[str] = None


class IntelligenceAnalysisRequest(BaseModel):
    query: str
    products: List[Dict[str, Any]]


class IntelligenceAnalysisResponse(BaseModel):
    query: str
    grouped_results: GroupedSearchResult
    smart_comparison: Optional[SmartComparison] = None
    mismatch_warnings: List[MismatchWarning] = []
    recommendations: List[SimilarProductRecommendation] = []
    total_products_analyzed: int = 0


class NormalizedProductDB(BaseModel):
    id: str
    canonical_id: str
    title: str
    brand: str
    model: str
    storage: Optional[str] = None
    ram: Optional[str] = None
    processor: Optional[str] = None
    color: Optional[str] = None
    condition: str = "New"
    variant: str = "Standard"
    category: str = "general"
    normalized_title: str
    normalized_hash: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
