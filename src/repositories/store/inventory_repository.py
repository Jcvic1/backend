from typing import Any, Dict, List, Optional

from sqlalchemy import and_, func, select, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Inventory, Product


class InventoryRepository:
    """Inventory data repository."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize repository with database session."""
        self.db: AsyncSession = db

    async def get_by_product_id(
        self, store_id: int, product_id: int
    ) -> Optional[Inventory]:
        """Get inventory by product ID."""
        try:
            stmt = select(Inventory).where(
                and_(Inventory.product_id == product_id, Inventory.store_id == store_id)
            )
            result = await self.db.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_by_store_id(self, store_id: int) -> List[Inventory]:
        """Get inventory by store ID."""
        try:
            stmt = select(Inventory).where(Inventory.store_id == store_id)
            result = await self.db.execute(stmt)
            return result.scalars().all()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def create(self, inventory_data: Dict[str, Any]) -> Inventory:
        """Create inventory."""
        try:
            inventory = Inventory(**inventory_data)
            self.db.add(inventory)
            await self.db.commit()
            await self.db.refresh(inventory)
            return inventory
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def update(
        self, store_id: int, product_id: int, update_data: Dict[str, Any]
    ) -> Optional[Inventory]:
        """Update inventory."""
        try:
            stmt = (
                update(Inventory)
                .where(
                    and_(
                        Inventory.product_id == product_id,
                        Inventory.store_id == store_id,
                    )
                )
                .values(**update_data)
            )
            await self.db.execute(stmt)
            await self.db.commit()
            return await self.get_by_product_id(store_id, product_id)
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def bulk_update(
        self, store_id: int, updates: List[Dict[str, Any]]
    ) -> List[Inventory]:
        """Bulk update inventory."""
        try:
            updated_items = []
            for update_data in updates:
                product_id = update_data.get("product_id")
                if not product_id:
                    continue

                del update_data["product_id"]
                inventory = await self.update(store_id, product_id, update_data)
                if inventory:
                    updated_items.append(inventory)

            return updated_items
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_low_stock_items(self, store_id: int) -> List[Inventory]:
        """Get low stock items."""
        try:
            stmt = select(Inventory).where(
                and_(
                    Inventory.store_id == store_id,
                    Inventory.quantity <= Inventory.low_stock_threshold,
                )
            )
            result = await self.db.execute(stmt)
            return result.scalars().all()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_out_of_stock_items(self, store_id: int) -> List[Inventory]:
        """Get out of stock items."""
        try:
            stmt = select(Inventory).where(
                and_(Inventory.store_id == store_id, Inventory.quantity == 0)
            )
            result = await self.db.execute(stmt)
            return result.scalars().all()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def update_stock_level(
        self, store_id: int, product_id: int, quantity_change: int
    ) -> Optional[Inventory]:
        """Update stock level."""
        try:
            inventory = await self.get_by_product_id(store_id, product_id)
            if not inventory:
                return None

            new_quantity = max(0, inventory.quantity + quantity_change)
            return await self.update(store_id, product_id, {"quantity": new_quantity})
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_inventory_stats(self, store_id: int) -> Dict[str, Any]:
        """Get inventory stats."""
        try:
            total_products = await self.db.execute(
                select(func.count(Inventory.id)).where(Inventory.store_id == store_id)
            )
            low_stock = await self.db.execute(
                select(func.count(Inventory.id)).where(
                    and_(
                        Inventory.store_id == store_id,
                        Inventory.quantity <= Inventory.low_stock_threshold,
                        Inventory.quantity > 0,
                    )
                )
            )
            out_of_stock = await self.db.execute(
                select(func.count(Inventory.id)).where(
                    and_(Inventory.store_id == store_id, Inventory.quantity == 0)
                )
            )
            total_value = await self.db.execute(
                select(func.sum(Inventory.quantity * Product.cost_price))
                .select_from(Inventory)
                .join(Product, Inventory.product_id == Product.id)
                .where(Inventory.store_id == store_id)
            )

            return {
                "total_products": total_products.scalar_one() or 0,
                "low_stock_products": low_stock.scalar_one() or 0,
                "out_of_stock_products": out_of_stock.scalar_one() or 0,
                "total_inventory_value": float(total_value.scalar_one() or 0),
            }
        except SQLAlchemyError:
            await self.db.rollback()
            raise
