from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.config.database import get_db
from src.controllers import OrderController
from src.middleware.auth_middleware import get_current_user
from src.middleware.permission_middleware import require_store_permission
from src.validators import (
    OrderCreate,
    OrderListResponse,
    OrderResponse,
    OrderUpdate,
    UserResponse,
)

router = APIRouter()


@router.get("/{store_id}/orders", response_model=OrderListResponse)
async def get_orders(
    store_id: int,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    status: Optional[str] = None,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> OrderListResponse:
    """Get orders."""

    await require_store_permission(db, current_user.id, store_id, "order.read")
    controller = OrderController(db)
    return await controller.get_orders(store_id, page, limit, status)


@router.get("/{store_id}/orders/{order_id}", response_model=OrderResponse)
async def get_order(
    store_id: int,
    order_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> OrderResponse:
    """Get order."""

    await require_store_permission(db, current_user.id, store_id, "order.read")
    controller = OrderController(db)
    return await controller.get_order(store_id, order_id)


@router.post(
    "/{store_id}/orders",
    status_code=status.HTTP_201_CREATED,
    response_model=OrderResponse,
)
async def create_order(
    store_id: int,
    order_data: OrderCreate,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> OrderResponse:
    """Create order."""

    await require_store_permission(db, current_user.id, store_id, "order.create")
    controller = OrderController(db)
    return await controller.create_order(store_id, order_data)


@router.put("/{store_id}/orders/{order_id}", response_model=OrderResponse)
async def update_order(
    store_id: int,
    order_id: int,
    order_data: OrderUpdate,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> OrderResponse:
    """Update order."""

    await require_store_permission(db, current_user.id, store_id, "order.update")
    controller = OrderController(db)
    return await controller.update_order(store_id, order_id, order_data)
