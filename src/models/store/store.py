from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from src.models.core.base import Base


class Store(Base):
    """Store model with resource composition."""

    __tablename__ = "stores"

    id = Column(Integer, primary_key=True, index=True)
    address = Column(Text, nullable=True)
    phone = Column(String(20), nullable=True)
    email = Column(String(255), nullable=True)
    website = Column(String(255), nullable=True)
    currency = Column(String(10), default="USD")
    timezone = Column(String(50), default="UTC")
    is_online = Column(Boolean, default=True)
    max_products = Column(Integer, default=1000)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Foreign keys
    resource_id = Column(
        Integer, ForeignKey("resources.id"), nullable=False, unique=True
    )

    # Store-specific relationships
    resource = relationship("Resource", back_populates="stores", lazy="joined")
    products = relationship("Product", back_populates="store", lazy="selectin")
    categories = relationship("Category", back_populates="store", lazy="selectin")
    inventory = relationship("Inventory", back_populates="store")
    orders = relationship("Order", back_populates="store")

    def to_dict(self) -> dict:
        """Convert instance to dictionary."""
        resource_data = {}
        if self.resource:
            resource_data = {
                "type": self.resource.type,
                "identifier": self.resource.identifier,
                "name": self.resource.name,
                "description": self.resource.description,
                "is_active": self.resource.is_active,
            }
        else:
            resource_data = {
                "type": "store",
                "identifier": f"store_{self.id}",
                "name": "Unknown Store",
                "description": None,
                "is_active": True,
            }

        return {
            "id": self.id,
            **resource_data,
            "address": self.address,
            "phone": self.phone,
            "email": self.email,
            "website": self.website,
            "currency": self.currency,
            "timezone": self.timezone,
            "is_online": self.is_online,
            "max_products": self.max_products,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "product_count": len(self.products) if self.products else 0,
            "category_count": len(self.categories) if self.categories else 0,
        }
