from typing import List

from src.repositories import InventoryRepository
from src.validators import BulkInventoryUpdate, InventoryResponse, InventoryUpdate


class InventoryService:
    """Inventory service."""

    def __init__(self, inventory_repository: InventoryRepository) -> None:
        """Initialize inventory service."""
        self.inventory_repo: InventoryRepository = inventory_repository

    async def get_inventory(self, store_id: int) -> List[InventoryResponse]:
        """Get inventory."""
        try:
            inventory = await self.inventory_repo.get_by_store_id(store_id)
            return [InventoryResponse(**item.to_dict()) for item in inventory]
        except Exception as e:
            raise Exception(f"Failed to get inventory: {str(e)}") from e

    async def get_product_inventory(
        self, store_id: int, product_id: int
    ) -> InventoryResponse:
        """Get product inventory."""
        try:
            inventory = await self.inventory_repo.get_by_product_id(
                store_id, product_id
            )
            if not inventory:
                raise Exception("Inventory not found")
            return InventoryResponse(**inventory.to_dict())
        except Exception as e:
            raise Exception(f"Failed to get product inventory: {str(e)}") from e

    async def update_inventory(
        self, store_id: int, product_id: int, inventory_data: InventoryUpdate
    ) -> InventoryResponse:
        """Update inventory."""
        try:
            inventory = await self.inventory_repo.get_by_product_id(
                store_id, product_id
            )
            if not inventory:
                raise Exception("Inventory not found")

            update_data = inventory_data.model_dump(exclude_unset=True)
            updated_inventory = await self.inventory_repo.update(
                store_id, product_id, update_data
            )
            return InventoryResponse(**updated_inventory.to_dict())
        except Exception as e:
            raise Exception(f"Failed to update inventory: {str(e)}") from e

    async def bulk_update_inventory(
        self, store_id: int, bulk_data: BulkInventoryUpdate
    ) -> List[InventoryResponse]:
        """Bulk update inventory."""
        try:
            updated_items = await self.inventory_repo.bulk_update(
                store_id, bulk_data.updates
            )
            return [InventoryResponse(**item.to_dict()) for item in updated_items]
        except Exception as e:
            raise Exception(f"Failed to bulk update inventory: {str(e)}") from e
