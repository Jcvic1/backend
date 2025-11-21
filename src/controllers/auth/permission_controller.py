from typing import List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from src.repositories import PermissionRepository
from src.services import PermissionService
from src.validators import (
    PermissionCreate,
    PermissionResponse,
    PermissionUpdate,
    RoleResponse,
)


class PermissionController:
    """Permission controller for managing system permissions."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize permission controller with database session."""
        self.permission_repo = PermissionRepository(db)
        self.permission_service = PermissionService(self.permission_repo)

    async def get_permissions(
        self, page: int, limit: int, search: Optional[str] = None
    ) -> List[PermissionResponse]:
        """Get paginated list of permissions with optional search filter."""
        return await self.permission_service.get_permissions(page, limit, search)

    async def get_permission(self, permission_id: int) -> PermissionResponse:
        """Get a specific permission by ID."""
        return await self.permission_service.get_permission(permission_id)

    async def create_permission(
        self, permission_data: PermissionCreate
    ) -> PermissionResponse:
        """Create a new permission."""
        return await self.permission_service.create_permission(permission_data)

    async def update_permission(
        self, permission_id: int, permission_data: PermissionUpdate
    ) -> PermissionResponse:
        """Update an existing permission."""
        return await self.permission_service.update_permission(
            permission_id, permission_data
        )

    async def delete_permission(self, permission_id: int) -> None:
        """Delete a permission by ID."""
        await self.permission_service.delete_permission(permission_id)

    async def get_permission_roles(self, permission_id: int) -> List[RoleResponse]:
        """Get all roles that have this permission assigned."""
        return await self.permission_service.get_permission_roles(permission_id)
