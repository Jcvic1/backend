from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.config.database import get_db
from src.controllers import RoleController
from src.middleware.auth_middleware import get_current_user
from src.middleware.permission_middleware import require_permission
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

router = APIRouter()


@router.get("/roles", response_model=List[RoleWithPermissionsResponse])
async def admin_get_roles(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    search: Optional[str] = None,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[RoleWithPermissionsResponse]:
    """Get paginated list of all roles."""

    await require_permission(db, current_user.id, "role.read")
    controller = RoleController(db)
    return await controller.get_roles(page, limit, search)


@router.get("/roles/{role_id}", response_model=RoleWithPermissionsResponse)
async def admin_get_role(
    role_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> RoleWithPermissionsResponse:
    """Get specific role by ID."""

    await require_permission(db, current_user.id, "role.read")
    controller = RoleController(db)
    return await controller.get_role(role_id)


@router.post("/roles", status_code=status.HTTP_201_CREATED, response_model=RoleResponse)
async def admin_create_role(
    role_data: RoleCreate,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> RoleResponse:
    """Create a new role."""

    await require_permission(db, current_user.id, "role.create")
    controller = RoleController(db)
    return await controller.create_role(role_data)


@router.put("/roles/{role_id}", response_model=RoleResponse)
async def admin_update_role(
    role_id: int,
    role_data: RoleUpdate,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> RoleResponse:
    """Update role information."""

    await require_permission(db, current_user.id, "role.update")
    controller = RoleController(db)
    return await controller.update_role(role_id, role_data)


@router.delete("/roles/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
async def admin_delete_role(
    role_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete a role."""

    await require_permission(db, current_user.id, "role.delete")
    controller = RoleController(db)
    await controller.delete_role(role_id)


@router.get("/roles/{role_id}/users", response_model=UserPaginatedResponse)
async def admin_get_role_users(
    role_id: int,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> UserPaginatedResponse:
    """Get users assigned to a role."""

    await require_permission(db, current_user.id, "role.read")
    controller = RoleController(db)
    return await controller.get_role_users(role_id, page, limit)


@router.get("/roles/{role_id}/permissions", response_model=List[PermissionResponse])
async def admin_get_role_permissions(
    role_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[PermissionResponse]:
    """Get permissions assigned to a role."""

    await require_permission(db, current_user.id, "role.read")
    controller = RoleController(db)
    return await controller.get_role_permissions(role_id)


@router.post(
    "/roles/{role_id}/permissions",
    status_code=status.HTTP_201_CREATED,
    response_model=RolePermissionResponse,
)
async def admin_add_permission_to_role(
    role_id: int,
    permission_data: RolePermissionCreate,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> RolePermissionResponse:
    """Add permission to a role."""

    await require_permission(db, current_user.id, "permission.assign")
    controller = RoleController(db)
    return await controller.add_permission_to_role(role_id, permission_data)


@router.delete(
    "/roles/{role_id}/permissions/{permission_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def admin_remove_permission_from_role(
    role_id: int,
    permission_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Remove permission from a role."""

    await require_permission(db, current_user.id, "permission.revoke")
    controller = RoleController(db)
    await controller.remove_permission_from_role(role_id, permission_id)


@router.post(
    "/roles/{role_id}/permissions/bulk",
    status_code=status.HTTP_201_CREATED,
    response_model=List[RolePermissionResponse],
)
async def admin_bulk_add_permissions_to_role(
    role_id: int,
    permission_ids: List[int],
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[RolePermissionResponse]:
    """Add multiple permissions to a role."""

    await require_permission(db, current_user.id, "permission.assign")
    controller = RoleController(db)
    return await controller.bulk_add_permissions_to_role(role_id, permission_ids)
