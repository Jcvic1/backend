from sqlalchemy import Column, DateTime, ForeignKey, Integer
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from src.models.core.base import Base


class UserRole(Base):
    """User-Role association with resource context."""

    __tablename__ = "user_roles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=False)
    resource_id = Column(Integer, ForeignKey("resources.id"), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="user_roles", lazy="joined")
    role = relationship("Role", back_populates="user_roles", lazy="joined")
    resource = relationship("Resource", back_populates="user_roles", lazy="joined")

    def to_dict(self) -> dict:
        """Convert instance to dictionary."""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "role_id": self.role_id,
            "resource_id": self.resource_id,
            "resource": self.resource.to_dict() if self.resource else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
