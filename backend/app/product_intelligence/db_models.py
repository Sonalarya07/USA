from sqlalchemy import (
    Column, String, Float, Integer, Boolean, Text,
    DateTime, ForeignKey, JSON, Enum as SAEnum
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum
from ..core.database import Base


class NormalizedProduct(Base):
    __tablename__ = "normalized_products"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    canonical_id = Column(String(64), unique=True, nullable=False, index=True)
    title = Column(String(1000), nullable=False)
    brand = Column(String(255))
    model = Column(String(255))
    storage = Column(String(100))
    ram = Column(String(100))
    processor = Column(String(255))
    color = Column(String(100))
    condition = Column(String(50), default="New")
    variant = Column(String(100), default="Standard")
    category = Column(String(100), default="general", index=True)
    normalized_title = Column(String(1000), nullable=False)
    normalized_hash = Column(String(64), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class ProductSpec(Base):
    __tablename__ = "product_specs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    product_id = Column(String(36), ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True)
    brand = Column(String(255))
    model = Column(String(255))
    storage = Column(String(100))
    ram = Column(String(100))
    processor = Column(String(255))
    color = Column(String(100))
    condition = Column(String(50), default="New")
    variant = Column(String(100))
    category = Column(String(100), default="general")
    size = Column(String(50))
    gender = Column(String(50))
    material = Column(String(255))
    capacity = Column(String(100))
    power = Column(String(100))
    raw_title = Column(String(1000))
    confidence = Column(Float, default=0.0)
    extracted_at = Column(DateTime(timezone=True), server_default=func.now())

    product = relationship("Product", backref="extracted_specs")


class ProductGroup(Base):
    __tablename__ = "product_groups"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    group_type = Column(String(50), nullable=False, index=True)
    label = Column(String(500))
    canonical_product_id = Column(String(36), ForeignKey("normalized_products.id", ondelete="SET NULL"))
    category = Column(String(100), index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    normalized_product = relationship("NormalizedProduct", backref="product_groups")


class ProductGroupMember(Base):
    __tablename__ = "product_group_members"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    group_id = Column(String(36), ForeignKey("product_groups.id", ondelete="CASCADE"), nullable=False, index=True)
    product_id = Column(String(36), ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True)
    match_confidence = Column(Float, default=0.0)
    added_at = Column(DateTime(timezone=True), server_default=func.now())
