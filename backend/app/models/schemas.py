from pydantic import BaseModel, HttpUrl, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class StoreEnum(str, Enum):
    amazon = "amazon"
    walmart = "walmart"
    bestbuy = "bestbuy"
    target = "target"
    ebay = "ebay"
    costco = "costco"
    newegg = "newegg"
    macys = "macys"
    # Indian stores
    flipkart = "flipkart"
    croma = "croma"
    reliance_digital = "reliance_digital"
    cashify = "cashify"
    vijay_sales = "vijay_sales"
    meesho = "meesho"
    myntra = "myntra"
    snapdeal = "snapdeal"
    tatacliq = "tatacliq"
    jiomart = "jiomart"
    other = "other"


class ProductBase(BaseModel):
    title: str
    store: StoreEnum
    url: str
    price: Optional[float] = None
    original_price: Optional[float] = None
    discount_percent: Optional[float] = None
    rating: Optional[float] = None
    review_count: Optional[int] = None
    image_url: Optional[str] = None
    image_urls: List[str] = []
    availability: Optional[str] = None
    delivery_date: Optional[str] = None
    free_shipping: bool = False
    seller_name: Optional[str] = None
    seller_rating: Optional[float] = None
    brand: Optional[str] = None
    model: Optional[str] = None
    warranty: Optional[str] = None
    return_policy: Optional[str] = None
    specifications: Dict[str, Any] = {}
    currency: str = "INR"


class ProductCreate(ProductBase):
    external_id: Optional[str] = None


class WebsiteMetadataResponse(BaseModel):
    domain: str
    website_name: str
    rating: float
    trust_level: str
    logo_url: Optional[str] = None
    category: Optional[str] = None

    class Config:
        from_attributes = True


class ProductResponse(ProductBase):
    id: str
    scraped_at: Optional[datetime] = None
    normalized_group_id: Optional[str] = None
    website_rating: Optional[WebsiteMetadataResponse] = None

    class Config:
        from_attributes = True


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500)
    stores: Optional[List[StoreEnum]] = None
    max_price: Optional[float] = None
    min_rating: Optional[float] = None
    page: int = Field(default=1, ge=1)
    limit: int = Field(default=20, ge=1, le=50)


class SearchResponse(BaseModel):
    query: str
    total: int
    products: List[ProductResponse]
    ai_recommendation: Optional["AIRecommendation"] = None
    search_id: Optional[str] = None
    intelligence_analysis: Optional[Dict[str, Any]] = None


class AIRecommendation(BaseModel):
    best_overall: Optional[ProductResponse] = None
    cheapest: Optional[ProductResponse] = None
    best_value: Optional[ProductResponse] = None
    fastest_delivery: Optional[ProductResponse] = None
    explanation: str = ""
    confidence: float = 0.0


class ReviewSummary(BaseModel):
    product_id: str
    pros: List[str] = []
    cons: List[str] = []
    summary: str = ""
    sentiment_score: float = 0.0
    fake_review_warning: bool = False
    total_analyzed: int = 0


class PriceAlertCreate(BaseModel):
    product_id: str
    user_email: EmailStr
    target_price: float


class PriceAlertResponse(BaseModel):
    id: str
    product_id: str
    user_email: str
    target_price: float
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class PriceHistoryPoint(BaseModel):
    price: float
    recorded_at: datetime


class ProductDetailResponse(ProductResponse):
    price_history: List[PriceHistoryPoint] = []
    review_summary: Optional[ReviewSummary] = None
    similar_products: List[ProductResponse] = []


class AIInsightRequest(BaseModel):
    product_ids: List[str]
    query: Optional[str] = None


class StreamToken(BaseModel):
    token: str
    done: bool = False
