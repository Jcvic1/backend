from typing import Optional

from src.repositories import OrderRepository
from src.validators import OrderCreate, OrderListResponse, OrderResponse, OrderUpdate


class OrderService:
    """Order service."""

    def __init__(self, order_repository: OrderRepository) -> None:
        """Initialize order service."""
        self.order_repo: OrderRepository = order_repository

    async def get_orders(
        self, store_id: int, page: int, limit: int, status: Optional[str]
    ) -> OrderListResponse:
        """Get orders."""
        try:
            data = await self.order_repo.get_paginated_orders(
                store_id, page, limit, status
            )
            return OrderListResponse(
                orders=[OrderResponse(**order.to_dict()) for order in data["orders"]],
                total=data["pagination"]["total"],
            )
        except Exception as e:
            raise Exception(f"Failed to get orders: {str(e)}") from e

    async def get_order(self, store_id: int, order_id: int) -> OrderResponse:
        """Get order."""
        try:
            order = await self.order_repo.get_by_id(store_id, order_id)
            if not order:
                raise Exception("Order not found")
            return OrderResponse(**order.to_dict())
        except Exception as e:
            raise Exception(f"Failed to get order: {str(e)}") from e

    async def create_order(
        self, store_id: int, order_data: OrderCreate
    ) -> OrderResponse:
        """Create order."""
        try:
            order_dict = order_data.model_dump()
            order_dict["store_id"] = store_id
            order = await self.order_repo.create(order_dict)
            return OrderResponse(**order.to_dict())
        except Exception as e:
            raise Exception(f"Failed to create order: {str(e)}") from e

    async def update_order(
        self, store_id: int, order_id: int, order_data: OrderUpdate
    ) -> OrderResponse:
        """Update order."""
        try:
            order = await self.order_repo.get_by_id(store_id, order_id)
            if not order:
                raise Exception("Order not found")

            update_data = order_data.model_dump(exclude_unset=True)
            updated_order = await self.order_repo.update(
                store_id, order_id, update_data
            )
            return OrderResponse(**updated_order.to_dict())
        except Exception as e:
            raise Exception(f"Failed to update order: {str(e)}") from e
