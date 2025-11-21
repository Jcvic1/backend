from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from src.models.core.base import Base


class Product(Base):
    """Product model - content that belongs to a store."""

    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    sku = Column(String(100), unique=True, index=True, nullable=False)
    price = Column(Float, nullable=False)
    compare_at_price = Column(Float, nullable=True)
    cost_price = Column(Float, nullable=True)
    is_active = Column(Boolean, default=True)
    is_digital = Column(Boolean, default=False)
    weight = Column(Float, nullable=True)
    dimensions = Column(String(100), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Foreign keys
    store_id = Column(Integer, ForeignKey("stores.id"), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)

    # Relationships
    store = relationship("Store", back_populates="products")
    category = relationship("Category", back_populates="products", lazy="selectin")
    inventory = relationship(
        "Inventory", back_populates="product", lazy="selectin", uselist=False
    )
    order_items = relationship("OrderItem", back_populates="product")

    def to_dict(self) -> dict:
        """Convert instance to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "sku": self.sku,
            "price": self.price,
            "compare_at_price": self.compare_at_price,
            "cost_price": self.cost_price,
            "is_active": self.is_active,
            "is_digital": self.is_digital,
            "weight": self.weight,
            "dimensions": self.dimensions,
            "store_id": self.store_id,
            "category_id": self.category_id,
            "category_name": self.category.name if self.category else None,
            "current_stock": self.inventory.quantity if self.inventory else 0,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
