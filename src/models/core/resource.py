from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from .base import Base


class Resource(Base):
    """Base resource model for permission context."""

    __tablename__ = "resources"

    id = Column(Integer, primary_key=True, index=True)
    type = Column(String(50), nullable=False)
    identifier = Column(String(100), nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user_roles = relationship("UserRole", back_populates="resource", lazy="select")
    stores = relationship("Store", back_populates="resource", lazy="select")

    def to_dict(self) -> dict:
        """Convert instance to dictionary."""
        return {
            "id": self.id,
            "type": self.type,
            "identifier": self.identifier,
            "name": self.name,
            "description": self.description,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
