from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from src.repositories import OrderRepository
from src.services import OrderService
from src.validators import OrderCreate, OrderListResponse, OrderResponse, OrderUpdate


class OrderController:
    """Order controller."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize order controller."""
        order_repo: OrderRepository = OrderRepository(db)
        self.order_service: OrderService = OrderService(order_repo)

    async def get_orders(
        self, store_id: int, page: int, limit: int, status: Optional[str]
    ) -> OrderListResponse:
        """Get orders."""
        return await self.order_service.get_orders(store_id, page, limit, status)

    async def get_order(self, store_id: int, order_id: int) -> OrderResponse:
        """Get order."""
        return await self.order_service.get_order(store_id, order_id)

    async def create_order(
        self, store_id: int, order_data: OrderCreate
    ) -> OrderResponse:
        """Create order."""
        return await self.order_service.create_order(store_id, order_data)

    async def update_order(
        self, store_id: int, order_id: int, order_data: OrderUpdate
    ) -> OrderResponse:
        """Update order."""
        return await self.order_service.update_order(store_id, order_id, order_data)
