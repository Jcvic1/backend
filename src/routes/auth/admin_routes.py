from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.config.database import get_db
from src.controllers import AdminController
from src.middleware.auth_middleware import get_current_user
from src.middleware.permission_middleware import require_permission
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

router = APIRouter()


# User Management Permissions
@router.get("/users", response_model=UserPaginatedResponse)
async def admin_get_users(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    search: Optional[str] = None,
    role: Optional[str] = None,
    is_active: Optional[bool] = None,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> UserPaginatedResponse:
    """Get paginated list of all users."""

    await require_permission(db, current_user.id, "user.read")
    controller = AdminController(db)
    return await controller.admin_get_users(page, limit, search, role, is_active)


@router.get("/users/{user_id}", response_model=UserResponse)
async def admin_get_user(
    user_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> UserResponse:
    """Get specific user by ID."""

    await require_permission(db, current_user.id, "user.read")
    controller = AdminController(db)
    return await controller.admin_get_user(user_id)


@router.post("/users", status_code=status.HTTP_201_CREATED, response_model=AuthResponse)
async def admin_create_user(
    user_data: UserRegister,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> AuthResponse:
    """Create a new user."""

    await require_permission(db, current_user.id, "user.create")
    controller = AdminController(db)
    return await controller.admin_create_user(user_data)


@router.put("/users/{user_id}", response_model=UserResponse)
async def admin_update_user(
    user_id: int,
    user_data: UserUpdate,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> UserResponse:
    """Update any user's information."""

    await require_permission(db, current_user.id, "user.update")
    controller = AdminController(db)
    return await controller.admin_update_user(user_id, user_data)


@router.patch("/users/{user_id}/activate", response_model=MessageResponse)
async def admin_activate_user(
    user_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> MessageResponse:
    """Activate a user account."""

    await require_permission(db, current_user.id, "user.activate")
    controller = AdminController(db)
    return await controller.admin_activate_user(user_id)


@router.patch("/users/{user_id}/deactivate", response_model=MessageResponse)
async def admin_deactivate_user(
    user_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> MessageResponse:
    """Deactivate a user account."""

    await require_permission(db, current_user.id, "user.deactivate")
    controller = AdminController(db)
    return await controller.admin_deactivate_user(user_id)


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def admin_delete_user(
    user_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Permanently delete a user account."""

    await require_permission(db, current_user.id, "user.delete")
    controller = AdminController(db)
    await controller.admin_delete_user(user_id)


@router.post("/users/{user_id}/impersonate", response_model=AuthResponse)
async def admin_impersonate_user(
    user_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> AuthResponse:
    """Impersonate a user."""

    await require_permission(db, current_user.id, "user.impersonate")
    controller = AdminController(db)
    return await controller.admin_impersonate_user(user_id)


# Role Management Permissions
@router.get("/users/{user_id}/roles", response_model=List[UserRoleResponse])
async def admin_get_user_roles(
    user_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[UserRoleResponse]:
    """Get all roles assigned to a user."""

    await require_permission(db, current_user.id, "role.read")
    controller = AdminController(db)
    return await controller.admin_get_user_roles(user_id)


@router.post(
    "/users/{user_id}/roles",
    status_code=status.HTTP_201_CREATED,
    response_model=UserRoleResponse,
)
async def admin_assign_role_to_user(
    user_id: int,
    role_data: UserRoleCreate,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> UserRoleResponse:
    """Assign a role to a user."""

    await require_permission(db, current_user.id, "role.assign")
    controller = AdminController(db)
    return await controller.admin_assign_role_to_user(user_id, role_data)


@router.put("/users/{user_id}/roles/{role_id}", response_model=UserRoleResponse)
async def admin_update_user_role(
    user_id: int,
    role_id: int,
    role_data: UserRoleUpdate,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> UserRoleResponse:
    """Update user role assignment."""

    await require_permission(db, current_user.id, "role.assign")
    controller = AdminController(db)
    return await controller.admin_update_user_role(user_id, role_id, role_data)


@router.delete(
    "/users/{user_id}/roles/{role_id}", status_code=status.HTTP_204_NO_CONTENT
)
async def admin_remove_role_from_user(
    user_id: int,
    role_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Remove a role from a user."""

    await require_permission(db, current_user.id, "role.revoke")
    controller = AdminController(db)
    await controller.admin_remove_role_from_user(user_id, role_id)


# Permission Management
@router.post(
    "/users/{user_id}/permissions/check", response_model=PermissionCheckResponse
)
async def admin_check_user_permission(
    user_id: int,
    permission_check: dict,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PermissionCheckResponse:
    """Check if a user has specific permission."""

    await require_permission(db, current_user.id, "permission.read")
    controller = AdminController(db)
    return await controller.admin_check_user_permission(user_id, permission_check)


@router.get("/users/{user_id}/permissions", response_model=UserPermissionsResponse)
async def admin_get_user_permissions(
    user_id: int,
    resource_type: Optional[str] = None,
    resource_identifier: Optional[str] = None,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> UserPermissionsResponse:
    """Get all permissions for a user."""

    await require_permission(db, current_user.id, "permission.read")
    controller = AdminController(db)
    return await controller.admin_get_user_permissions(
        user_id, resource_type, resource_identifier
    )


# Bulk Operations
@router.post(
    "/users/{user_id}/roles/bulk",
    status_code=status.HTTP_201_CREATED,
    response_model=List[UserRoleResponse],
)
async def admin_bulk_assign_roles_to_user(
    user_id: int,
    role_data_list: List[UserRoleCreate],
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[UserRoleResponse]:
    """Assign multiple roles to a user."""

    await require_permission(db, current_user.id, "role.assign")
    controller = AdminController(db)
    return await controller.admin_bulk_assign_roles_to_user(user_id, role_data_list)


@router.put("/users/bulk/activate", response_model=MessageResponse)
async def admin_bulk_activate_users(
    user_ids: List[int],
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> MessageResponse:
    """Activate multiple users."""

    await require_permission(db, current_user.id, "user.activate")
    controller = AdminController(db)
    return await controller.admin_bulk_activate_users(user_ids)


@router.put("/users/bulk/deactivate", response_model=MessageResponse)
async def admin_bulk_deactivate_users(
    user_ids: List[int],
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> MessageResponse:
    """Deactivate multiple users."""

    await require_permission(db, current_user.id, "user.deactivate")
    controller = AdminController(db)
    return await controller.admin_bulk_deactivate_users(user_ids)


# Analytics
@router.get("/stats", response_model=AdminStatsResponse)
async def admin_get_stats(
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> AdminStatsResponse:
    """Get system statistics."""

    await require_permission(db, current_user.id, "analytics.read")
    controller = AdminController(db)
    return await controller.admin_get_stats()
