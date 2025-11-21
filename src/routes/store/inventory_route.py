from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.config.database import get_db
from src.controllers import InventoryController
from src.middleware.auth_middleware import get_current_user
from src.middleware.permission_middleware import require_store_permission
from src.validators import (
    BulkInventoryUpdate,
    InventoryResponse,
    InventoryUpdate,
    UserResponse,
)

router = APIRouter()


@router.get("/{store_id}/inventory", response_model=List[InventoryResponse])
async def get_inventory(
    store_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[InventoryResponse]:
    """Get inventory."""

    await require_store_permission(db, current_user.id, store_id, "inventory.read")
    controller = InventoryController(db)
    return await controller.get_inventory(store_id)


@router.get("/{store_id}/inventory/{product_id}", response_model=InventoryResponse)
async def get_product_inventory(
    store_id: int,
    product_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> InventoryResponse:
    """Get product inventory."""

    await require_store_permission(db, current_user.id, store_id, "inventory.read")
    controller = InventoryController(db)
    return await controller.get_product_inventory(store_id, product_id)


@router.put("/{store_id}/inventory/{product_id}", response_model=InventoryResponse)
async def update_inventory(
    store_id: int,
    product_id: int,
    inventory_data: InventoryUpdate,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> InventoryResponse:
    """Update inventory."""

    await require_store_permission(db, current_user.id, store_id, "inventory.update")
    controller = InventoryController(db)
    return await controller.update_inventory(store_id, product_id, inventory_data)


@router.post("/{store_id}/inventory/bulk", response_model=List[InventoryResponse])
async def bulk_update_inventory(
    store_id: int,
    bulk_data: BulkInventoryUpdate,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[InventoryResponse]:
    """Bulk update inventory."""

    await require_store_permission(db, current_user.id, store_id, "inventory.update")
    controller = InventoryController(db)
    return await controller.bulk_update_inventory(store_id, bulk_data)
