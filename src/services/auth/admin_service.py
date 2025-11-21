from typing import Any, Dict, List, Optional

from fastapi.exceptions import RequestValidationError

from src.core.jwt import JWTManager
from src.core.permission_checker import PermissionChecker
from src.repositories import AdminRepository, RoleRepository, UserRepository
from src.services.auth.user_service import UserService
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


class AdminService(UserService):
    """Admin authentication service with extended admin capabilities."""

    def __init__(
        self,
        user_repository: UserRepository,
        admin_repository: AdminRepository,
        role_repository: RoleRepository,
        jwt_manager: JWTManager,
    ) -> None:
        """Initialize admin auth service with dependencies."""
        super().__init__(user_repository, jwt_manager)
        self.admin_repository = admin_repository
        self.role_repo = role_repository

    async def get_users(
        self,
        page: int,
        limit: int,
        search: Optional[str] = None,
        role: Optional[str] = None,
        is_active: Optional[bool] = None,
    ) -> UserPaginatedResponse:
        """Get users."""
        data: Dict[str, Any] = await self.admin_repository.get_paginated_users(
            page, limit, search, role, is_active
        )

        if not data:
            raise RequestValidationError("Users not found") from None

        return UserPaginatedResponse(
            users=[UserResponse(**user.to_dict()) for user in data["users"]],
            pagination=data["pagination"],
        )

    async def get_user(self, user_id: int) -> UserResponse:
        """Get user."""
        user = await self.user_repository.get_by_id(user_id)
        if not user:
            raise Exception("User not found")
        return UserResponse(**user.to_dict())

    async def register(self, user_data: UserRegister) -> AuthResponse:
        """Admin: Create a new user with role assignment."""
        try:
            existing_user = await self.user_repository.get_by_email(user_data.email)
            if existing_user:
                raise Exception("User already exists with this email")

            user_dict = user_data.dict()
            user_dict["password_hash"] = self._hash_password(user_data.password)
            del user_dict["password"]

            user = await self.user_repository.create(user_dict)
            return AuthResponse(
                user=UserResponse(**user.to_dict()), tokens=self._generate_tokens(user)
            )
        except Exception as e:
            raise Exception(f"Failed to create user: {str(e)}") from e

    async def update_user(self, user_id: int, user_data: UserUpdate) -> UserResponse:
        """Admin: Update any user's information."""
        try:
            user = await self.user_repository.get_by_id(user_id)
            if not user:
                raise Exception("User not found")

            update_data = user_data.model_dump(exclude_unset=True)

            if "email" in update_data and update_data["email"] != user.email:
                existing_user = await self.user_repository.get_by_email(
                    update_data["email"]
                )
                if existing_user and existing_user.id != user_id:
                    raise Exception("Email already in use by another user")

            updated_user = await self.user_repository.update(user_id, update_data)
            if not updated_user:
                raise Exception("Failed to update user")

            return UserResponse(**updated_user.to_dict())
        except Exception as e:
            raise Exception(f"Failed to update user: {str(e)}") from e

    async def activate_user(self, user_id: int) -> MessageResponse:
        """Admin: Activate a user account."""
        try:
            user = await self.user_repository.get_by_id(user_id)
            if not user:
                raise Exception("User not found")

            updated_user = await self.user_repository.update(
                user_id, {"is_active": True}
            )
            if not updated_user:
                raise Exception("Failed to activate user")

            return MessageResponse(message="User activated successfully")
        except Exception as e:
            raise Exception(f"Failed to activate user: {str(e)}") from e

    async def deactivate_user(self, user_id: int) -> MessageResponse:
        """Admin: Deactivate a user account."""
        try:
            user = await self.user_repository.get_by_id(user_id)
            if not user:
                raise Exception("User not found")

            updated_user = await self.user_repository.update(
                user_id, {"is_active": False}
            )
            if not updated_user:
                raise Exception("Failed to deactivate user")

            return MessageResponse(message="User deactivated successfully")
        except Exception as e:
            raise Exception(f"Failed to deactivate user: {str(e)}") from e

    async def delete_user(self, user_id: int) -> None:
        """Admin: Permanently delete a user account."""
        try:
            user = await self.user_repository.get_by_id(user_id)
            if not user:
                raise Exception("User not found")

            success = await self.admin_repository.hard_delete(user_id)
            if not success:
                raise Exception("Failed to delete user")
        except Exception as e:
            raise Exception(f"Failed to delete user: {str(e)}") from e

    async def impersonate_user(self, user_id: int) -> AuthResponse:
        """Admin: Impersonate a user (get tokens as that user)."""
        try:
            user = await self.user_repository.get_by_id(user_id)
            if not user or not user.is_active:
                raise Exception("User not found or inactive")

            tokens = self._generate_tokens(user)

            return AuthResponse(user=UserResponse(**user.to_dict()), tokens=tokens)
        except Exception as e:
            raise Exception(f"Failed to impersonate user: {str(e)}") from e

    async def get_user_roles(self, user_id: int) -> List[UserRoleResponse]:
        """Get user roles."""
        try:
            user_roles = await self.admin_repository.get_user_roles(user_id)
            return [UserRoleResponse(**ur.to_dict()) for ur in user_roles]
        except Exception as e:
            raise Exception(f"Failed to get user roles: {str(e)}") from e

    async def assign_role_to_user(
        self, user_id: int, role_data: UserRoleCreate
    ) -> UserRoleResponse:
        """Assign role to user."""
        try:
            user = await self.user_repository.get_by_id(user_id)
            if not user:
                raise Exception("User not found")

            role = await self.role_repo.get_by_id(role_data.role_id)
            if not role:
                raise Exception("Role not found")

            existing = await self.admin_repository.get_user_role_association(
                user_id, role_data.role_id, role_data.resource_id
            )
            if existing:
                raise Exception("Role already assigned to user")

            user_role = await self.admin_repository.assign_role_to_user(
                user_id, role_data.role_id, role_data.resource_id
            )
            return UserRoleResponse(**user_role.to_dict())
        except Exception as e:
            raise Exception(f"Failed to assign role to user: {str(e)}") from e

    async def update_user_role(
        self, user_id: int, role_id: int, role_data: UserRoleUpdate
    ) -> UserRoleResponse:
        """Update user role."""
        try:
            updated = await self.admin_repository.update_user_role(
                user_id, role_id, role_data.model_dump(exclude_unset=True)
            )
            return UserRoleResponse(**updated.to_dict())
        except Exception as e:
            raise Exception(f"Failed to update user role: {str(e)}") from e

    async def remove_role_from_user(self, user_id: int, role_id: int) -> None:
        """Remove role from user."""
        try:
            await self.admin_repository.remove_role_from_user(user_id, role_id)
        except Exception as e:
            raise Exception(f"Failed to remove role from user: {str(e)}") from e

    async def check_user_permission(
        self, user_id: int, permission_check: dict
    ) -> PermissionCheckResponse:
        """Check user permission."""
        try:
            checker = PermissionChecker(self.user_repository.db)
            has_permission = await checker.check_permission(
                user_id=user_id,
                permission_code=permission_check.get("permission_code"),
                resource_type=permission_check.get("resource_type"),
                resource_identifier=permission_check.get("resource_identifier"),
            )
            return PermissionCheckResponse(
                has_permission=has_permission,
                user_id=user_id,
                permission_code=permission_check.get("permission_code"),
                resource_type=permission_check.get("resource_type"),
                resource_identifier=permission_check.get("resource_identifier"),
            )
        except Exception as e:
            raise Exception(f"Failed to check permission: {str(e)}") from e

    async def get_user_permissions(
        self,
        user_id: int,
        resource_type: Optional[str] = None,
        resource_identifier: Optional[str] = None,
    ) -> UserPermissionsResponse:
        """Get user permissions."""
        try:
            checker = PermissionChecker(self.user_repository.db)
            permissions = await checker.get_user_permissions(
                user_id, resource_type, resource_identifier
            )
            accessible_resources = await checker.get_accessible_resources(
                user_id, resource_type or "all"
            )

            return UserPermissionsResponse(
                user_id=user_id,
                permissions=permissions,
                accessible_resources=accessible_resources,
            )
        except Exception as e:
            raise Exception(f"Failed to get user permissions: {str(e)}") from e

    async def bulk_assign_roles_to_user(
        self, user_id: int, role_data_list: List[UserRoleCreate]
    ) -> List[UserRoleResponse]:
        """Bulk assign roles to user."""
        try:
            user_roles = []
            for role_data in role_data_list:
                user_role = await self.assign_role_to_user(user_id, role_data)
                user_roles.append(user_role)
            return user_roles
        except Exception as e:
            raise Exception(f"Failed to bulk assign roles: {str(e)}") from e

    async def bulk_activate_users(self, user_ids: List[int]) -> MessageResponse:
        """Bulk activate users."""
        try:
            updated_count = await self.admin_repository.bulk_update_status(
                user_ids, True
            )
            return MessageResponse(message=f"Activated {updated_count} users")
        except Exception as e:
            raise Exception(f"Failed to bulk activate users: {str(e)}") from e

    async def bulk_deactivate_users(self, user_ids: List[int]) -> MessageResponse:
        """Bulk deactivate users."""
        try:
            updated_count = await self.admin_repository.bulk_update_status(
                user_ids, False
            )
            return MessageResponse(message=f"Deactivated {updated_count} users")
        except Exception as e:
            raise Exception(f"Failed to bulk deactivate users: {str(e)}") from e

    async def get_stats(self) -> AdminStatsResponse:
        """Admin: Get system statistics."""
        try:
            total_users = await self.admin_repository.get_count()
            active_users = await self.admin_repository.get_count(is_active=True)
            admin_users = await self.admin_repository.get_count(role="admin")

            recent_signups = await self.admin_repository.get_recent_signups(days=7)

            user_growth = await self.admin_repository.get_user_growth(days=30)

            return AdminStatsResponse(
                total_users=total_users,
                active_users=active_users,
                admin_users=admin_users,
                recent_signups=[user.to_dict() for user in recent_signups],
                user_growth=user_growth,
            )
        except Exception as e:
            raise Exception(f"Failed to get admin stats: {str(e)}") from e
