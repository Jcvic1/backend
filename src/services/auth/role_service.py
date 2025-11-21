from typing import List, Optional

from src.repositories import RoleRepository
from src.validators import (
    PermissionResponse,
    RoleCreate,
    RolePermissionCreate,
    RolePermissionResponse,
    RoleResponse,
    RoleUpdate,
    RoleWithPermissionsResponse,
    UserPaginatedResponse,
    UserResponse,
)


class RoleService:
    """Role service."""

    def __init__(
        self,
        role_repository: RoleRepository,
    ) -> None:
        """Initialize role service with dependencies."""
        self.role_repo: RoleRepository = role_repository

    async def get_roles(
        self, page: int, limit: int, search: Optional[str] = None
    ) -> List[RoleWithPermissionsResponse]:
        """Get roles."""
        try:
            data = await self.role_repo.get_paginated_roles_with_permissions(
                page, limit, search
            )
            roles = []
            for role_dict in data["roles"]:
                role_dict["permissions"] = [
                    PermissionResponse(**perm.to_dict())
                    for perm in role_dict.get("permissions", [])
                ]
                roles.append(RoleWithPermissionsResponse(**role_dict))
            return roles
        except Exception as e:
            raise Exception(f"Failed to get roles: {str(e)}") from e

    async def get_role(self, role_id: int) -> RoleWithPermissionsResponse:
        """Get role."""
        try:
            role_data = await self.role_repo.get_role_with_permissions(role_id)
            if not role_data:
                raise Exception("Role not found")

            role_data["permissions"] = [
                PermissionResponse(**perm.to_dict())
                for perm in role_data.get("permissions", [])
            ]
            return RoleWithPermissionsResponse(**role_data)
        except Exception as e:
            raise Exception(f"Failed to get role: {str(e)}") from e

    async def create_role(self, role_data: RoleCreate) -> RoleResponse:
        """Create role."""
        try:
            existing = await self.role_repo.get_by_name(role_data.name)
            if existing:
                raise Exception("Role with this name already exists")

            role = await self.role_repo.create(role_data.dict())
            return RoleResponse(**role.to_dict())
        except Exception as e:
            raise Exception(f"Failed to create role: {str(e)}") from e

    async def update_role(self, role_id: int, role_data: RoleUpdate) -> RoleResponse:
        """Update role."""
        try:
            role = await self.role_repo.get_by_id(role_id)
            if not role:
                raise Exception("Role not found")

            update_data = role_data.model_dump(exclude_unset=True)
            if "name" in update_data and update_data["name"] != role.name:
                existing = await self.role_repo.get_by_name(update_data["name"])
                if existing:
                    raise Exception("Role name already in use")

            updated = await self.role_repo.update(role_id, update_data)
            return RoleResponse(**updated.to_dict())
        except Exception as e:
            raise Exception(f"Failed to update role: {str(e)}") from e

    async def delete_role(self, role_id: int) -> None:
        """Delete role."""
        try:
            role = await self.role_repo.get_by_id(role_id)
            if not role:
                raise Exception("Role not found")

            user_count = await self.role_repo.get_user_count_with_role(role_id)
            if user_count > 0:
                raise Exception("Cannot delete role that is assigned to users")

            await self.role_repo.delete(role_id)
        except Exception as e:
            raise Exception(f"Failed to delete role: {str(e)}") from e

    async def get_role_users(
        self, role_id: int, page: int, limit: int
    ) -> UserPaginatedResponse:
        """Get role users."""
        try:
            data = await self.role_repo.get_users_by_role_paginated(
                role_id, page, limit
            )
            return UserPaginatedResponse(
                users=[UserResponse(**user.to_dict()) for user in data["users"]],
                pagination=data["pagination"],
            )
        except Exception as e:
            raise Exception(f"Failed to get role users: {str(e)}") from e

    async def get_role_permissions(self, role_id: int) -> List[PermissionResponse]:
        """Get role permissions."""
        try:
            permissions = await self.role_repo.get_role_permissions(role_id)
            return [PermissionResponse(**perm.to_dict()) for perm in permissions]
        except Exception as e:
            raise Exception(f"Failed to get role permissions: {str(e)}") from e

    async def add_permission_to_role(
        self, role_id: int, permission_data: RolePermissionCreate
    ) -> RolePermissionResponse:
        """Add permission to role."""
        try:
            role = await self.role_repo.get_by_id(role_id)
            if not role:
                raise Exception("Role not found")

            existing = await self.role_repo.get_role_permission_association(
                role_id, permission_data.permission_id
            )
            if existing:
                raise Exception("Permission already assigned to role")

            association = await self.role_repo.add_permission_to_role(
                role_id, permission_data.permission_id
            )
            return RolePermissionResponse(**association.to_dict())
        except Exception as e:
            raise Exception(f"Failed to add permission to role: {str(e)}") from e

    async def remove_permission_from_role(
        self, role_id: int, permission_id: int
    ) -> None:
        """Remove permission from role."""
        try:
            await self.role_repo.remove_permission_from_role(role_id, permission_id)
        except Exception as e:
            raise Exception(f"Failed to remove permission from role: {str(e)}") from e

    async def bulk_add_permissions_to_role(
        self, role_id: int, permission_ids: List[int]
    ) -> List[RolePermissionResponse]:
        """Bulk add permissions to role."""
        try:
            associations = await self.role_repo.bulk_add_permissions_to_role(
                role_id, permission_ids
            )
            return [RolePermissionResponse(**assoc.to_dict()) for assoc in associations]
        except Exception as e:
            raise Exception(f"Failed to bulk add permissions: {str(e)}") from e
