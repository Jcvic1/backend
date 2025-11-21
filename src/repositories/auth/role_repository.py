from typing import Any, Dict, List, Optional

from sqlalchemy import and_, delete, func, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from src.models import Permission, Role, RolePermission, User, UserRole


class RoleRepository:
    """Role data repository."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize repository with database session."""
        self.db: AsyncSession = db

    async def get_by_id(self, role_id: int) -> Optional[Role]:
        """Get role by ID."""
        try:
            stmt = select(Role).where(Role.id == role_id)
            result = await self.db.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_by_name(self, name: str) -> Optional[Role]:
        """Get role by name."""
        try:
            stmt = select(Role).where(Role.name == name)
            result = await self.db.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def create(self, role_data: Dict[str, Any]) -> Role:
        """Create new role."""
        try:
            role = Role(**role_data)
            self.db.add(role)
            await self.db.commit()
            await self.db.refresh(role)
            return role
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def update(self, role_id: int, update_data: Dict[str, Any]) -> Optional[Role]:
        """Update role data."""
        try:
            stmt = update(Role).where(Role.id == role_id).values(**update_data)
            await self.db.execute(stmt)
            await self.db.commit()

            # Return updated role
            return await self.get_by_id(role_id)
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def delete(self, role_id: int) -> bool:
        """Delete role."""
        try:
            stmt = delete(Role).where(Role.id == role_id)
            result = await self.db.execute(stmt)
            await self.db.commit()
            return result.rowcount > 0
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_users_by_role_paginated(
        self, role_id: int, page: int, limit: int
    ) -> Dict[str, Any]:
        """Get users by role paginated."""
        try:
            stmt = select(User).join(UserRole).where(UserRole.role_id == role_id)

            count_stmt = select(func.count()).select_from(stmt.subquery())
            total_result = await self.db.execute(count_stmt)
            total = total_result.scalar_one() or 0

            offset = (page - 1) * limit
            stmt = stmt.offset(offset).limit(limit)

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

    async def get_paginated_roles_with_permissions(
        self,
        page: int = 1,
        limit: int = 10,
        search: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get paginated roles with filters."""
        try:
            stmt = select(Role)

            if search:
                stmt = stmt.where(Role.name.ilike(f"%{search}%"))

            count_stmt = select(func.count()).select_from(stmt.subquery())
            total_result = await self.db.execute(count_stmt)
            total = total_result.scalar_one() or 0

            offset = (page - 1) * limit
            stmt = stmt.offset(offset).limit(limit)

            result = await self.db.execute(stmt)
            roles = result.scalars().all()

            roles_with_perms = []
            for role in roles:
                role_dict = role.to_dict()
                role_dict["permissions"] = await self.get_role_permissions(role.id)
                roles_with_perms.append(role_dict)

            return {
                "roles": roles_with_perms,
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

    async def get_role_with_permissions(self, role_id: int) -> Optional[Dict[str, Any]]:
        """Get role with permissions."""
        try:
            role = await self.get_by_id(role_id)
            if not role:
                return None

            role_dict = role.to_dict()
            role_dict["permissions"] = await self.get_role_permissions(role_id)
            return role_dict
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_role_permissions(self, role_id: int) -> List[Permission]:
        """Get role permissions."""
        try:
            stmt = (
                select(Permission)
                .join(RolePermission, Permission.id == RolePermission.permission_id)
                .where(RolePermission.role_id == role_id)
            )
            result = await self.db.execute(stmt)
            return result.scalars().all()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_role_permission_association(
        self, role_id: int, permission_id: int
    ) -> Optional[RolePermission]:
        """Get role permission association."""
        try:
            stmt = select(RolePermission).where(
                and_(
                    RolePermission.role_id == role_id,
                    RolePermission.permission_id == permission_id,
                )
            )
            result = await self.db.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def add_permission_to_role(
        self, role_id: int, permission_id: int
    ) -> RolePermission:
        """Add permission to role."""
        try:
            role_perm = RolePermission(role_id=role_id, permission_id=permission_id)
            self.db.add(role_perm)
            await self.db.commit()
            await self.db.refresh(role_perm)
            return role_perm
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def remove_permission_from_role(
        self, role_id: int, permission_id: int
    ) -> bool:
        """Remove permission from role."""
        try:
            stmt = delete(RolePermission).where(
                and_(
                    RolePermission.role_id == role_id,
                    RolePermission.permission_id == permission_id,
                )
            )
            result = await self.db.execute(stmt)
            await self.db.commit()
            return result.rowcount > 0
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def bulk_add_permissions_to_role(
        self, role_id: int, permission_ids: List[int]
    ) -> List[RolePermission]:
        """Bulk add permissions to role."""
        try:
            role_perms = []
            for perm_id in permission_ids:
                role_perm = RolePermission(role_id=role_id, permission_id=perm_id)
                role_perms.append(role_perm)
                self.db.add(role_perm)

            await self.db.commit()
            for role_perm in role_perms:
                await self.db.refresh(role_perm)
            return role_perms
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_role_count_with_permission(self, permission_id: int) -> int:
        """Get role count with permission."""
        try:
            stmt = select(func.count(RolePermission.id)).where(
                RolePermission.permission_id == permission_id
            )
            result = await self.db.execute(stmt)
            return result.scalar_one() or 0
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_all_roles(self) -> List[Role]:
        """Get all roles."""
        try:
            stmt = select(Role).order_by(Role.name)
            result = await self.db.execute(stmt)
            return result.scalars().all()
        except SQLAlchemyError:
            await self.db.rollback()
            raise
