from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.config.database import get_db
from src.controllers import CategoryController
from src.middleware.auth_middleware import get_current_user
from src.middleware.permission_middleware import require_store_permission
from src.validators import (
    CategoryCreate,
    CategoryListResponse,
    CategoryResponse,
    CategoryUpdate,
    UserResponse,
)

router = APIRouter()


@router.get("/{store_id}/categories", response_model=CategoryListResponse)
async def get_categories(
    store_id: int,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CategoryListResponse:
    """Get categories."""

    await require_store_permission(db, current_user.id, store_id, "category.read")
    controller = CategoryController(db)
    return await controller.get_categories(store_id, page, limit, search, is_active)


@router.get("/{store_id}/categories/{category_id}", response_model=CategoryResponse)
async def get_category(
    store_id: int,
    category_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CategoryResponse:
    """Get category."""

    await require_store_permission(db, current_user.id, store_id, "category.read")
    controller = CategoryController(db)
    return await controller.get_category(store_id, category_id)


@router.post(
    "/{store_id}/categories",
    status_code=status.HTTP_201_CREATED,
    response_model=CategoryResponse,
)
async def create_category(
    store_id: int,
    category_data: CategoryCreate,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CategoryResponse:
    """Create category."""

    await require_store_permission(db, current_user.id, store_id, "category.create")
    controller = CategoryController(db)
    return await controller.create_category(store_id, category_data)


@router.put("/{store_id}/categories/{category_id}", response_model=CategoryResponse)
async def update_category(
    store_id: int,
    category_id: int,
    category_data: CategoryUpdate,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CategoryResponse:
    """Update category."""

    await require_store_permission(db, current_user.id, store_id, "category.update")
    controller = CategoryController(db)
    return await controller.update_category(store_id, category_id, category_data)


@router.delete(
    "/{store_id}/categories/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_category(
    store_id: int,
    category_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete category."""

    await require_store_permission(db, current_user.id, store_id, "category.delete")
    controller = CategoryController(db)
    await controller.delete_category(store_id, category_id)
