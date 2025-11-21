from typing import Any, Dict, List, Optional

from sqlalchemy import delete, func, or_, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from src.models import Permission, Role, RolePermission


class PermissionRepository:
    """Permission data repository."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize repository with database session."""
        self.db: AsyncSession = db

    async def get_by_id(self, permission_id: int) -> Optional[Permission]:
        """Get permission by ID."""
        try:
            stmt = select(Permission).where(Permission.id == permission_id)
            result = await self.db.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_by_code(self, code: str) -> Optional[Permission]:
        """Get permission by code."""
        try:
            stmt = select(Permission).where(Permission.code == code)
            result = await self.db.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def create(self, permission_data: Dict[str, Any]) -> Permission:
        """Create new permission."""
        try:
            permission = Permission(**permission_data)
            self.db.add(permission)
            await self.db.commit()
            await self.db.refresh(permission)
            return permission
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def update(
        self, permission_id: int, update_data: Dict[str, Any]
    ) -> Optional[Permission]:
        """Update permission data."""
        try:
            stmt = (
                update(Permission)
                .where(Permission.id == permission_id)
                .values(**update_data)
            )
            await self.db.execute(stmt)
            await self.db.commit()

            # Return updated permission
            return await self.get_by_id(permission_id)
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def delete(self, permission_id: int) -> bool:
        """Delete permission."""
        try:
            stmt = delete(Permission).where(Permission.id == permission_id)
            result = await self.db.execute(stmt)
            await self.db.commit()
            return result.rowcount > 0
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_paginated_permissions(
        self,
        page: int = 1,
        limit: int = 10,
        search: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get paginated permissions with filters."""
        try:
            stmt = select(Permission)

            if search:
                stmt = stmt.where(
                    or_(
                        Permission.name.ilike(f"%{search}%"),
                        Permission.code.ilike(f"%{search}%"),
                    )
                )

            count_stmt = select(func.count()).select_from(stmt.subquery())
            total_result = await self.db.execute(count_stmt)
            total = total_result.scalar_one() or 0

            offset = (page - 1) * limit
            stmt = stmt.offset(offset).limit(limit)

            result = await self.db.execute(stmt)
            permissions = result.scalars().all()

            return {
                "permissions": permissions,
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

    async def get_permission_roles(self, permission_id: int) -> List[Role]:
        """Get permission roles."""
        try:
            stmt = (
                select(Role)
                .join(RolePermission, Role.id == RolePermission.role_id)
                .where(RolePermission.permission_id == permission_id)
            )
            result = await self.db.execute(stmt)
            return result.scalars().all()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_all_permissions(self) -> List[Permission]:
        """Get all permissions."""
        try:
            stmt = select(Permission).order_by(Permission.name)
            result = await self.db.execute(stmt)
            return result.scalars().all()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_permissions_by_codes(self, codes: List[str]) -> List[Permission]:
        """Get permissions by codes."""
        try:
            stmt = select(Permission).where(Permission.code.in_(codes))
            result = await self.db.execute(stmt)
            return result.scalars().all()
        except SQLAlchemyError:
            await self.db.rollback()
            raise
