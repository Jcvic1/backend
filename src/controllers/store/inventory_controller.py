from typing import List

from sqlalchemy.ext.asyncio import AsyncSession

from src.repositories import InventoryRepository
from src.services import InventoryService
from src.validators import BulkInventoryUpdate, InventoryResponse, InventoryUpdate


class InventoryController:
    """Inventory controller."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize inventory controller."""
        inventory_repo: InventoryRepository = InventoryRepository(db)
        self.inventory_service: InventoryService = InventoryService(inventory_repo)

    async def get_inventory(self, store_id: int) -> List[InventoryResponse]:
        """Get inventory."""
        return await self.inventory_service.get_inventory(store_id)

    async def get_product_inventory(
        self, store_id: int, product_id: int
    ) -> InventoryResponse:
        """Get product inventory."""
        return await self.inventory_service.get_product_inventory(store_id, product_id)

    async def update_inventory(
        self, store_id: int, product_id: int, inventory_data: InventoryUpdate
    ) -> InventoryResponse:
        """Update inventory."""
        return await self.inventory_service.update_inventory(
            store_id, product_id, inventory_data
        )

    async def bulk_update_inventory(
        self, store_id: int, bulk_data: BulkInventoryUpdate
    ) -> List[InventoryResponse]:
        """Bulk update inventory."""
        return await self.inventory_service.bulk_update_inventory(store_id, bulk_data)
