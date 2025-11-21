from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from sqlalchemy import and_, delete, func, or_, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from src.models import Role, User, UserRole


class AdminRepository:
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

    async def restore_user(self, user_id: int) -> Optional[User]:
        """Restore soft-deleted user."""
        try:
            stmt = update(User).where(User.id == user_id).values(is_active=True)
            result = await self.db.execute(stmt)
            await self.db.commit()

            if result.rowcount > 0:
                return await self.get_by_id(user_id)
            return None
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_paginated_users(
        self,
        page: int = 1,
        limit: int = 10,
        search: Optional[str] = None,
        role: Optional[str] = None,
        is_active: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Get paginated users with filters."""
        try:
            # Build base query
            stmt = select(User)

            # Apply filters
            if search:
                stmt = stmt.where(
                    or_(
                        User.first_name.ilike(f"%{search}%"),
                        User.last_name.ilike(f"%{search}%"),
                        User.middle_name.ilike(f"%{search}%"),
                        User.email.ilike(f"%{search}%"),
                    )
                )

            if role:
                stmt = (
                    stmt.join(User.user_roles)
                    .join(UserRole.role)
                    .where(Role.name.ilike(f"%{role}%"))
                )

            if is_active is not None:
                stmt = stmt.where(User.is_active == is_active)

            # Get total count
            count_stmt = select(func.count()).select_from(stmt.subquery())
            total_result = await self.db.execute(count_stmt)
            total = total_result.scalar_one() or 0

            # Apply pagination
            offset = (page - 1) * limit
            stmt = stmt.offset(offset).limit(limit)

            # Execute query
            result = await self.db.execute(stmt)
            users = result.scalars().all()

            return {
                "users": users,
                "pagination": {
                    "page": page,
                    "limit": limit,
                    "total": total,
                    "total_pages": (total + limit - 1) // limit if limit > 0 else 0,
                },
            }
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_count(
        self, role: Optional[str] = None, is_active: Optional[bool] = None
    ) -> int:
        """Get count of users with optional filters."""
        try:
            stmt = select(func.count(User.id))

            if role:
                stmt = (
                    stmt.join(User.user_roles)
                    .join(UserRole.role)
                    .where(Role.name.ilike(f"%{role}%"))
                )
            if is_active is not None:
                stmt = stmt.where(User.is_active == is_active)

            result = await self.db.execute(stmt)
            return result.scalar_one() or 0
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_recent_signups(self, days: int = 7) -> List[User]:
        """Get users who signed up recently."""
        try:
            since_date = datetime.utcnow() - timedelta(days=days)
            stmt = (
                select(User)
                .where(User.created_at >= since_date)
                .order_by(User.created_at.desc())
            )
            result = await self.db.execute(stmt)
            return result.scalars().all()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_user_growth(self, days: int = 30) -> Dict[str, int]:
        """Get user growth statistics for the last N days."""
        try:
            growth_data = {}
            for i in range(days):
                date = datetime.utcnow() - timedelta(days=i)
                start_of_day = date.replace(hour=0, minute=0, second=0, microsecond=0)
                end_of_day = date.replace(
                    hour=23, minute=59, second=59, microsecond=999999
                )

                stmt = select(func.count(User.id)).where(
                    and_(User.created_at >= start_of_day, User.created_at <= end_of_day)
                )
                result = await self.db.execute(stmt)
                count = result.scalar_one() or 0
                growth_data[date.strftime("%Y-%m-%d")] = count

            return growth_data
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def hard_delete(self, user_id: int) -> bool:
        """Permanently delete user by ID."""
        try:
            stmt = delete(User).where(User.id == user_id)
            result = await self.db.execute(stmt)
            await self.db.commit()
            return result.rowcount > 0
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_users_by_ids(self, user_ids: List[int]) -> List[User]:
        """Get multiple users by their IDs."""
        try:
            if not user_ids:
                return []

            stmt = select(User).where(User.id.in_(user_ids))
            result = await self.db.execute(stmt)
            return result.scalars().all()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def search_users(self, search_term: str, limit: int = 20) -> List[User]:
        """Search users by name or email."""
        try:
            stmt = (
                select(User)
                .where(
                    or_(
                        User.first_name.ilike(f"%{search_term}%"),
                        User.last_name.ilike(f"%{search_term}%"),
                        User.middle_name.ilike(f"%{search_term}%"),
                        User.email.ilike(f"%{search_term}%"),
                    )
                )
                .limit(limit)
            )
            result = await self.db.execute(stmt)
            return result.scalars().all()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_user_roles(self, user_id: int) -> List[UserRole]:
        """Get user roles."""
        try:
            stmt = select(UserRole).where(UserRole.user_id == user_id)
            result = await self.db.execute(stmt)
            return result.scalars().all()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_user_role_association(
        self, user_id: int, role_id: int, resource_id: Optional[int] = None
    ) -> Optional[UserRole]:
        """Get user role association."""
        try:
            stmt = select(UserRole).where(
                and_(
                    UserRole.user_id == user_id,
                    UserRole.role_id == role_id,
                    UserRole.resource_id == resource_id,
                )
            )
            result = await self.db.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def assign_role_to_user(
        self, user_id: int, role_id: int, resource_id: Optional[int] = None
    ) -> UserRole:
        """Assign role to user."""
        try:
            user_role = UserRole(
                user_id=user_id, role_id=role_id, resource_id=resource_id
            )
            self.db.add(user_role)
            await self.db.commit()
            await self.db.refresh(user_role)
            return user_role
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def update_user_role(
        self, user_id: int, role_id: int, update_data: Dict[str, Any]
    ) -> Optional[UserRole]:
        """Update user role."""
        try:
            stmt = (
                update(UserRole)
                .where(and_(UserRole.user_id == user_id, UserRole.role_id == role_id))
                .values(**update_data)
            )
            await self.db.execute(stmt)
            await self.db.commit()

            stmt = select(UserRole).where(
                and_(UserRole.user_id == user_id, UserRole.role_id == role_id)
            )
            result = await self.db.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def remove_role_from_user(self, user_id: int, role_id: int) -> bool:
        """Remove role from user."""
        try:
            stmt = delete(UserRole).where(
                and_(UserRole.user_id == user_id, UserRole.role_id == role_id)
            )
            result = await self.db.execute(stmt)
            await self.db.commit()
            return result.rowcount > 0
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_user_count_with_role(self, role_id: int) -> int:
        """Get user count with role."""
        try:
            stmt = select(func.count(UserRole.id)).where(UserRole.role_id == role_id)
            result = await self.db.execute(stmt)
            return result.scalar_one() or 0
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def bulk_update_status(self, user_ids: List[int], is_active: bool) -> int:
        """Bulk update user status."""
        try:
            if not user_ids:
                return 0

            stmt = update(User).where(User.id.in_(user_ids)).values(is_active=is_active)
            result = await self.db.execute(stmt)
            await self.db.commit()
            return result.rowcount
        except SQLAlchemyError:
            await self.db.rollback()
            raise
