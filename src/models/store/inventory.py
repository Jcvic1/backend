from sqlalchemy import Column, DateTime, ForeignKey, Integer
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from src.models.core.base import Base


class Inventory(Base):
    """Inventory tracking model."""

    __tablename__ = "inventory"

    id = Column(Integer, primary_key=True, index=True)
    quantity = Column(Integer, default=0, nullable=False)
    low_stock_threshold = Column(Integer, default=5)
    reorder_quantity = Column(Integer, default=25)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Foreign keys
    product_id = Column(Integer, ForeignKey("products.id"), unique=True, nullable=False)
    store_id = Column(Integer, ForeignKey("stores.id"), nullable=False)

    # Relationships
    product = relationship("Product", back_populates="inventory", lazy="selectin")
    store = relationship("Store", back_populates="inventory")

    @property
    def is_low_stock(self) -> bool:
        """Bool value for low stock"""
        return self.quantity <= self.low_stock_threshold

    @property
    def is_out_of_stock(self) -> bool:
        """Bool value for out of stock"""
        return self.quantity <= 0

    def to_dict(self) -> dict:
        """Convert instance to dictionary."""
        return {
            "id": self.id,
            "quantity": self.quantity,
            "low_stock_threshold": self.low_stock_threshold,
            "reorder_quantity": self.reorder_quantity,
            "is_low_stock": self.is_low_stock,
            "is_out_of_stock": self.is_out_of_stock,
            "product_id": self.product_id,
            "product_name": self.product.name if self.product else None,
            "store_id": self.store_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
