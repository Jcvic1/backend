from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.config.database import get_db
from src.controllers import StoreController
from src.middleware.auth_middleware import get_current_user
from src.middleware.permission_middleware import (
    require_permission,
    require_store_permission,
)
from src.validators import (
    StoreCreate,
    StoreListResponse,
    StoreResponse,
    StoreStatsResponse,
    StoreUpdate,
    UserResponse,
)

router = APIRouter()


@router.get("/", response_model=StoreListResponse)
async def get_stores(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> StoreListResponse:
    """Get stores."""

    await require_permission(db, current_user.id, "store.read")
    controller = StoreController(db)
    return await controller.get_stores(page, limit, search, is_active)


@router.get("/{store_id}", response_model=StoreResponse)
async def get_store(
    store_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> StoreResponse:
    """Get store."""

    await require_permission(db, current_user.id, "store.read")
    controller = StoreController(db)
    return await controller.get_store(store_id)


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=StoreResponse)
async def create_store(
    store_data: StoreCreate,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> StoreResponse:
    """Create store."""

    await require_permission(db, current_user.id, "store.create")
    controller = StoreController(db)
    return await controller.create_store(store_data)


@router.put("/{store_id}", response_model=StoreResponse)
async def update_store(
    store_id: int,
    store_data: StoreUpdate,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> StoreResponse:
    """Update store."""

    await require_store_permission(db, current_user.id, store_id, "store.update")
    controller = StoreController(db)
    return await controller.update_store(store_id, store_data)


@router.delete("/{store_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_store(
    store_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete store."""

    await require_store_permission(db, current_user.id, store_id, "store.delete")
    controller = StoreController(db)
    await controller.delete_store(store_id)


@router.get("/{store_id}/stats", response_model=StoreStatsResponse)
async def get_store_stats(
    store_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> StoreStatsResponse:
    """Get store stats."""

    await require_store_permission(db, current_user.id, store_id, "analytics.read")
    controller = StoreController(db)
    return await controller.get_store_stats(store_id)
