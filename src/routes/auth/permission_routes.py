from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.config.database import get_db
from src.controllers import PermissionController
from src.middleware.auth_middleware import get_current_user
from src.middleware.permission_middleware import require_permission
from src.validators import (
    PermissionCreate,
    PermissionResponse,
    PermissionUpdate,
    RoleResponse,
    UserResponse,
)

router = APIRouter()


@router.get("/permissions", response_model=List[PermissionResponse])
async def admin_get_permissions(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    search: Optional[str] = None,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[PermissionResponse]:
    """Get paginated list of all permissions."""

    await require_permission(db, current_user.id, "permission.read")
    controller = PermissionController(db)
    return await controller.get_permissions(page, limit, search)


@router.get("/permissions/{permission_id}", response_model=PermissionResponse)
async def admin_get_permission(
    permission_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PermissionResponse:
    """Get specific permission by ID."""

    await require_permission(db, current_user.id, "permission.read")
    controller = PermissionController(db)
    return await controller.get_permission(permission_id)


@router.post(
    "/permissions",
    status_code=status.HTTP_201_CREATED,
    response_model=PermissionResponse,
)
async def admin_create_permission(
    permission_data: PermissionCreate,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PermissionResponse:
    """Create a new permission."""

    await require_permission(db, current_user.id, "permission.create")
    controller = PermissionController(db)
    return await controller.create_permission(permission_data)


@router.put("/permissions/{permission_id}", response_model=PermissionResponse)
async def admin_update_permission(
    permission_id: int,
    permission_data: PermissionUpdate,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PermissionResponse:
    """Update permission information."""

    await require_permission(db, current_user.id, "permission.update")
    controller = PermissionController(db)
    return await controller.update_permission(permission_id, permission_data)


@router.delete("/permissions/{permission_id}", status_code=status.HTTP_204_NO_CONTENT)
async def admin_delete_permission(
    permission_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete a permission."""

    await require_permission(db, current_user.id, "permission.delete")
    controller = PermissionController(db)
    await controller.delete_permission(permission_id)


@router.get("/permissions/{permission_id}/roles", response_model=List[RoleResponse])
async def admin_get_permission_roles(
    permission_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[RoleResponse]:
    """Get roles that have this permission."""

    await require_permission(db, current_user.id, "permission.read")
    controller = PermissionController(db)
    return await controller.get_permission_roles(permission_id)
