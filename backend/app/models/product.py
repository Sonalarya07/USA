from sqlalchemy import (
    Column, String, Float, Integer, Boolean, Text,
    DateTime, ForeignKey, JSON, Enum as SAEnum
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum
from ..core.database import Base


class StoreEnum(str, enum.Enum):
    amazon = "amazon"
    walmart = "walmart"
    bestbuy = "bestbuy"
    target = "target"
    ebay = "ebay"
    costco = "costco"
    newegg = "newegg"
    macys = "macys"


class Product(Base):
    __tablename__ = "products"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    store = Column(SAEnum(StoreEnum), nullable=False, index=True)
    external_id = Column(String(255), index=True)
    title = Column(String(1000), nullable=False)
    brand = Column(String(255))
    model = Column(String(255))
    url = Column(Text, nullable=False)
    image_url = Column(Text)
    image_urls = Column(JSON, default=list)

    price = Column(Float)
    original_price = Column(Float)
    discount_percent = Column(Float)
    currency = Column(String(10), default="USD")

    rating = Column(Float)
    review_count = Column(Integer, default=0)
    seller_name = Column(String(500))
    seller_rating = Column(Float)

    availability = Column(String(255))
    delivery_date = Column(String(255))
    free_shipping = Column(Boolean, default=False)

    warranty = Column(String(500))
    return_policy = Column(String(500))
    specifications = Column(JSON, default=dict)

    category = Column(String(255), index=True)
    normalized_group_id = Column(String(36), index=True)

    is_active = Column(Boolean, default=True)
    scraped_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    price_history = relationship("PriceHistory", back_populates="product", cascade="all, delete-orphan")
    alerts = relationship("PriceAlert", back_populates="product")


class PriceHistory(Base):
    __tablename__ = "price_history"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    product_id = Column(String(36), ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True)
    price = Column(Float, nullable=False)
    recorded_at = Column(DateTime(timezone=True), server_default=func.now())

    product = relationship("Product", back_populates="price_history")


class PriceAlert(Base):
    __tablename__ = "price_alerts"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    product_id = Column(String(36), ForeignKey("products.id"), nullable=False, index=True)
    user_email = Column(String(255), nullable=False)
    target_price = Column(Float, nullable=False)
    is_active = Column(Boolean, default=True)
    triggered_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    product = relationship("Product", back_populates="alerts")


class SearchQuery(Base):
    __tablename__ = "search_queries"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    query = Column(String(1000), nullable=False)
    normalized_query = Column(String(1000))
    result_count = Column(Integer, default=0)
    session_id = Column(String(255), index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class WebsiteMetadata(Base):
    __tablename__ = "website_metadata"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    domain = Column(String(255), unique=True, nullable=False, index=True)
    website_name = Column(String(255), nullable=False)
    rating = Column(Float, nullable=False, default=2.5)
    trust_level = Column(String(50), nullable=False, default="Unknown")
    logo_url = Column(Text)
    category = Column(String(100))
    total_reviews = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    last_updated = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
