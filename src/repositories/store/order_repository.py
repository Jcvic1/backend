from typing import Any, Dict, List, Optional

from sqlalchemy import and_, func, select, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Order, OrderItem


class OrderRepository:
    """Order data repository."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize repository with database session."""
        self.db: AsyncSession = db

    async def get_by_id(self, store_id: int, order_id: int) -> Optional[Order]:
        """Get order by ID."""
        try:
            stmt = select(Order).where(
                and_(Order.id == order_id, Order.store_id == store_id)
            )
            result = await self.db.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_by_order_number(
        self, store_id: int, order_number: str
    ) -> Optional[Order]:
        """Get order by order number."""
        try:
            stmt = select(Order).where(
                and_(Order.order_number == order_number, Order.store_id == store_id)
            )
            result = await self.db.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def create(self, order_data: Dict[str, Any]) -> Order:
        """Create order."""
        try:
            order = Order(**order_data)
            self.db.add(order)
            await self.db.commit()
            await self.db.refresh(order)
            return order
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def update(
        self, store_id: int, order_id: int, update_data: Dict[str, Any]
    ) -> Optional[Order]:
        """Update order."""
        try:
            stmt = (
                update(Order)
                .where(and_(Order.id == order_id, Order.store_id == store_id))
                .values(**update_data)
            )
            await self.db.execute(stmt)
            await self.db.commit()
            return await self.get_by_id(store_id, order_id)
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_paginated_orders(
        self, store_id: int, page: int, limit: int, status: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get paginated orders."""
        try:
            stmt = select(Order).where(Order.store_id == store_id)

            if status:
                stmt = stmt.where(Order.status == status)

            count_stmt = select(func.count()).select_from(stmt.subquery())
            total_result = await self.db.execute(count_stmt)
            total = total_result.scalar_one() or 0

            offset = (page - 1) * limit
            stmt = stmt.offset(offset).limit(limit).order_by(Order.created_at.desc())

            result = await self.db.execute(stmt)
            orders = result.scalars().all()

            return {
                "orders": orders,
                "pagination": {
                    "page": page,
                    "limit": limit,
                    "total": total,
                    "total_pages": (total + limit - 1) // limit if limit > 0 else 0,
                },
            }
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def create_order_with_items(
        self, order_data: Dict[str, Any], items_data: List[Dict[str, Any]]
    ) -> Order:
        """Create order with items."""
        try:
            order = Order(**order_data)
            self.db.add(order)
            await self.db.flush()

            for item_data in items_data:
                item_data["order_id"] = order.id
                order_item = OrderItem(**item_data)
                self.db.add(order_item)

            await self.db.commit()
            await self.db.refresh(order)
            return order
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_order_with_items(
        self, store_id: int, order_id: int
    ) -> Optional[Order]:
        """Get order with items."""
        try:
            stmt = select(Order).where(
                and_(Order.id == order_id, Order.store_id == store_id)
            )
            result = await self.db.execute(stmt)
            order = result.scalar_one_or_none()

            if order:
                await self.db.refresh(order, ["items"])

            return order
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_orders_by_customer(
        self, store_id: int, customer_email: str
    ) -> List[Order]:
        """Get orders by customer."""
        try:
            stmt = (
                select(Order)
                .where(
                    and_(
                        Order.store_id == store_id,
                        Order.customer_email == customer_email,
                    )
                )
                .order_by(Order.created_at.desc())
            )
            result = await self.db.execute(stmt)
            return result.scalars().all()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_order_stats(self, store_id: int) -> Dict[str, Any]:
        """Get order stats."""
        try:
            total_orders = await self.db.execute(
                select(func.count(Order.id)).where(Order.store_id == store_id)
            )
            pending_orders = await self.db.execute(
                select(func.count(Order.id)).where(
                    and_(Order.store_id == store_id, Order.status == "pending")
                )
            )
            total_revenue = await self.db.execute(
                select(func.sum(Order.final_amount)).where(Order.store_id == store_id)
            )

            return {
                "total_orders": total_orders.scalar_one() or 0,
                "pending_orders": pending_orders.scalar_one() or 0,
                "total_revenue": float(total_revenue.scalar_one() or 0),
            }
        except SQLAlchemyError:
            await self.db.rollback()
            raise
