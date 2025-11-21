from typing import Optional

from sqlalchemy import and_, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Resource


class ResourceRepository:
    """Resource data repository."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize repository with database session."""
        self.db: AsyncSession = db

    async def get_by_type_and_identifier(
        self, resource_type: str, identifier: str
    ) -> Optional[Resource]:
        """Get resource by type and identifier."""
        try:
            stmt = select(Resource).where(
                and_(
                    Resource.type == resource_type,
                    Resource.identifier == identifier,
                    Resource.is_active == True,
                )
            )
            result = await self.db.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError:
            await self.db.rollback()
            raise
