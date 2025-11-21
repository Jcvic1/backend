from typing import List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from src.controllers.auth.user_controller import UserController
from src.core.jwt import JWTManager
from src.repositories.auth import AdminRepository, RoleRepository, UserRepository
from src.services import AdminService
from src.validators import (
    AdminStatsResponse,
    AuthResponse,
    MessageResponse,
    PermissionCheckResponse,
    UserPaginatedResponse,
    UserPermissionsResponse,
    UserRegister,
    UserResponse,
    UserRoleCreate,
    UserRoleResponse,
    UserRoleUpdate,
    UserUpdate,
)


class AdminController(UserController):
    """Admin authentication controller."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize admin auth controller with database session."""
        super().__init__(db)
        user_repo: UserRepository = UserRepository(db)
        jwt_manager: JWTManager = JWTManager()
        self.role_repo = RoleRepository(db)
        self.admin_repo = AdminRepository(db)
        self.service: AdminService = AdminService(
            user_repo, self.admin_repo, self.role_repo, jwt_manager
        )

    async def admin_get_users(
        self,
        page: int = 1,
        limit: int = 10,
        search: Optional[str] = None,
        role: Optional[str] = None,
        is_active: Optional[bool] = None,
    ) -> UserPaginatedResponse:
        """Admin: Get paginated list of users with filters."""
        return await self.service.get_users(page, limit, search, role, is_active)

    async def admin_get_user(self, user_id: int) -> UserResponse:
        """Admin: Get specific user by ID."""
        return await self.service.get_user(user_id)

    async def admin_create_user(self, user_data: UserRegister) -> AuthResponse:
        """Admin: Create a new user with role assignment."""
        return await self.service.register(user_data)

    async def admin_update_user(
        self, user_id: int, update_data: UserUpdate
    ) -> UserResponse:
        """Admin: Update any user's information."""
        return await self.service.update_user(user_id, update_data)

    async def admin_activate_user(self, user_id: int) -> MessageResponse:
        """Admin: Activate a user account."""
        return await self.service.activate_user(user_id)

    async def admin_deactivate_user(self, user_id: int) -> MessageResponse:
        """Admin: Deactivate a user account."""
        return await self.service.deactivate_user(user_id)

    async def admin_delete_user(self, user_id: int) -> None:
        """Admin: Permanently delete a user account."""
        await self.service.delete_user(user_id)

    async def admin_impersonate_user(self, user_id: int) -> AuthResponse:
        """Admin: Impersonate a user."""
        return await self.service.impersonate_user(user_id)

    async def admin_get_user_roles(self, user_id: int) -> List[UserRoleResponse]:
        """Admin: Get all roles assigned to a specific user."""
        return await self.service.get_user_roles(user_id)

    async def admin_assign_role_to_user(
        self, user_id: int, role_data: UserRoleCreate
    ) -> UserRoleResponse:
        """Admin: Assign a role to a user."""
        return await self.service.assign_role_to_user(user_id, role_data)

    async def admin_update_user_role(
        self, user_id: int, role_id: int, role_data: UserRoleUpdate
    ) -> UserRoleResponse:
        """Admin: Update a specific role assignment for a user."""
        return await self.service.update_user_role(user_id, role_id, role_data)

    async def admin_remove_role_from_user(self, user_id: int, role_id: int) -> None:
        """Admin: Remove a specific role from a user."""
        await self.service.remove_role_from_user(user_id, role_id)

    async def admin_check_user_permission(
        self, user_id: int, permission_check: dict
    ) -> PermissionCheckResponse:
        """Admin: Check if a user has a specific permission."""
        return await self.service.check_user_permission(user_id, permission_check)

    async def admin_get_user_permissions(
        self,
        user_id: int,
        resource_type: Optional[str] = None,
        resource_identifier: Optional[str] = None,
    ) -> UserPermissionsResponse:
        """Admin: Get all permissions for a user, optionally filtered by resource type and identifier."""
        return await self.service.get_user_permissions(
            user_id, resource_type, resource_identifier
        )

    async def admin_bulk_assign_roles_to_user(
        self, user_id: int, role_data_list: List[UserRoleCreate]
    ) -> List[UserRoleResponse]:
        """Admin: Assign multiple roles to a user in a single operation."""
        return await self.service.bulk_assign_roles_to_user(user_id, role_data_list)

    async def admin_bulk_activate_users(self, user_ids: List[int]) -> MessageResponse:
        """Admin: Activate multiple user accounts in bulk."""
        return await self.service.bulk_activate_users(user_ids)

    async def admin_bulk_deactivate_users(self, user_ids: List[int]) -> MessageResponse:
        """Admin: Deactivate multiple user accounts in bulk."""
        return await self.service.bulk_deactivate_users(user_ids)

    async def admin_get_stats(self) -> AdminStatsResponse:
        """Admin: Get system statistics."""
        return await self.service.get_stats()
