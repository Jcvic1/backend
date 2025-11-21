from typing import List, Optional

from src.repositories.auth.permission_repository import PermissionRepository
from src.validators.auth_validator import (
    PermissionCreate,
    PermissionResponse,
    PermissionUpdate,
    RoleResponse,
)


class PermissionService:
    """Permission service."""

    def __init__(self, permission_repository: PermissionRepository) -> None:
        """Initialize permission service with dependencies."""
        self.permission_repository: PermissionRepository = permission_repository

    async def get_permissions(
        self, page: int, limit: int, search: Optional[str] = None
    ) -> List[PermissionResponse]:
        """Get permissions."""
        try:
            data = await self.permission_repository.get_paginated_permissions(
                page, limit, search
            )
            return [
                PermissionResponse(**perm.to_dict()) for perm in data["permissions"]
            ]
        except Exception as e:
            raise Exception(f"Failed to get permissions: {str(e)}") from e

    async def get_permission(self, permission_id: int) -> PermissionResponse:
        """Get permission."""
        try:
            permission = await self.permission_repository.get_by_id(permission_id)
            if not permission:
                raise Exception("Permission not found")
            return PermissionResponse(**permission.to_dict())
        except Exception as e:
            raise Exception(f"Failed to get permission: {str(e)}") from e

    async def create_permission(
        self, permission_data: PermissionCreate
    ) -> PermissionResponse:
        """Create permission."""
        try:
            existing = await self.permission_repository.get_by_code(
                permission_data.code
            )
            if existing:
                raise Exception("Permission with this code already exists")

            permission = await self.permission_repository.create(
                permission_data.model_dump()
            )
            return PermissionResponse(**permission.to_dict())
        except Exception as e:
            raise Exception(f"Failed to create permission: {str(e)}") from e

    async def update_permission(
        self, permission_id: int, permission_data: PermissionUpdate
    ) -> PermissionResponse:
        """Update permission."""
        try:
            permission = await self.permission_repository.get_by_id(permission_id)
            if not permission:
                raise Exception("Permission not found")

            update_data = permission_data.model_dump(exclude_unset=True)
            if "code" in update_data and update_data["code"] != permission.code:
                existing = await self.permission_repository.get_by_code(
                    update_data["code"]
                )
                if existing:
                    raise Exception("Permission code already in use")

            updated = await self.permission_repository.update(
                permission_id, update_data
            )
            return PermissionResponse(**updated.to_dict())
        except Exception as e:
            raise Exception(f"Failed to update permission: {str(e)}") from e

    async def delete_permission(self, permission_id: int) -> None:
        """Delete permission."""
        try:
            permission = await self.permission_repository.get_by_id(permission_id)
            if not permission:
                raise Exception("Permission not found")

            role_count = (
                await self.permission_repository.get_role_count_with_permission(
                    permission_id
                )
            )
            if role_count > 0:
                raise Exception("Cannot delete permission that is assigned to roles")

            await self.permission_repository.delete(permission_id)
        except Exception as e:
            raise Exception(f"Failed to delete permission: {str(e)}") from e

    async def get_permission_roles(self, permission_id: int) -> List[RoleResponse]:
        """Get permission roles."""
        try:
            roles = await self.permission_repository.get_permission_roles(permission_id)
            return [RoleResponse(**role.to_dict()) for role in roles]
        except Exception as e:
            raise Exception(f"Failed to get permission roles: {str(e)}") from e
