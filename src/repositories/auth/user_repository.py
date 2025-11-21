from datetime import datetime
from typing import Any, Dict, Optional

from sqlalchemy import update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from src.models import User


class UserRepository:
    """User data repository."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize repository with database session."""
        self.db: AsyncSession = db

    async def get_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID."""
        try:
            stmt = select(User).where(User.id == user_id)
            result = await self.db.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        try:
            stmt = select(User).where(User.email == email)
            result = await self.db.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def create(self, user_data: Dict[str, Any]) -> User:
        """Create new user."""
        try:
            user = User(**user_data)
            self.db.add(user)
            await self.db.commit()
            await self.db.refresh(user)
            return user
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def update(self, user_id: int, update_data: Dict[str, Any]) -> Optional[User]:
        """Update user data."""
        try:
            stmt = update(User).where(User.id == user_id).values(**update_data)
            await self.db.execute(stmt)
            await self.db.commit()

            # Return updated user
            return await self.get_by_id(user_id)
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def update_password(self, user_id: int, password_hash: str) -> Optional[User]:
        """Update user password."""
        try:
            stmt = (
                update(User)
                .where(User.id == user_id)
                .values(password_hash=password_hash)
            )
            result = await self.db.execute(stmt)
            await self.db.commit()

            if result.rowcount > 0:
                return await self.get_by_id(user_id)
            return None
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def update_last_login(self, user_id: int) -> Optional[User]:
        """Update user's last login timestamp."""
        try:
            stmt = (
                update(User)
                .where(User.id == user_id)
                .values(last_login=datetime.utcnow())
            )
            result = await self.db.execute(stmt)
            await self.db.commit()

            if result.rowcount > 0:
                return await self.get_by_id(user_id)
            return None
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def soft_delete(self, user_id: int) -> Optional[User]:
        """Soft delete user by setting is_active to False."""
        try:
            stmt = update(User).where(User.id == user_id).values(is_active=False)
            result = await self.db.execute(stmt)
            await self.db.commit()

            if result.rowcount > 0:
                return await self.get_by_id(user_id)
            return None
        except SQLAlchemyError:
            await self.db.rollback()
            raise
