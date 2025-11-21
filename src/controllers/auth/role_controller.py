from typing import List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from src.repositories import RoleRepository
from src.services import RoleService
from src.validators import (
    PermissionResponse,
    RoleCreate,
    RolePermissionCreate,
    RolePermissionResponse,
    RoleResponse,
    RoleUpdate,
    RoleWithPermissionsResponse,
    UserPaginatedResponse,
)


class RoleController:
    """Role controller for managing user roles and permissions."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize role controller with database session."""
        self.role_repo = RoleRepository(db)
        self.role_service = RoleService(self.role_repo)

    async def get_roles(
        self, page: int, limit: int, search: Optional[str] = None
    ) -> List[RoleWithPermissionsResponse]:
        """Get paginated list of roles with their permissions and optional search filter."""
        return await self.role_service.get_roles(page, limit, search)

    async def get_role(self, role_id: int) -> RoleWithPermissionsResponse:
        """Get a specific role by ID with its permissions."""
        return await self.role_service.get_role(role_id)

    async def create_role(self, role_data: RoleCreate) -> RoleResponse:
        """Create a new role."""
        return await self.role_service.create_role(role_data)

    async def update_role(self, role_id: int, role_data: RoleUpdate) -> RoleResponse:
        """Update an existing role."""
        return await self.role_service.update_role(role_id, role_data)

    async def delete_role(self, role_id: int) -> None:
        """Delete a role by ID."""
        await self.role_service.delete_role(role_id)

    async def get_role_users(
        self, role_id: int, page: int, limit: int
    ) -> UserPaginatedResponse:
        """Get paginated list of users assigned to a specific role."""
        return await self.role_service.get_role_users(role_id, page, limit)

    async def get_role_permissions(self, role_id: int) -> List[PermissionResponse]:
        """Get all permissions assigned to a specific role."""
        return await self.role_service.get_role_permissions(role_id)

    async def add_permission_to_role(
        self, role_id: int, permission_data: RolePermissionCreate
    ) -> RolePermissionResponse:
        """Add a permission to a role."""
        return await self.role_service.add_permission_to_role(role_id, permission_data)

    async def remove_permission_from_role(
        self, role_id: int, permission_id: int
    ) -> None:
        """Remove a permission from a role."""
        await self.role_service.remove_permission_from_role(role_id, permission_id)

    async def bulk_add_permissions_to_role(
        self, role_id: int, permission_ids: List[int]
    ) -> List[RolePermissionResponse]:
        """Add multiple permissions to a role in bulk."""
        return await self.role_service.bulk_add_permissions_to_role(
            role_id, permission_ids
        )
