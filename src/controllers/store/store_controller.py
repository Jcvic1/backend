from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from src.repositories import StoreRepository
from src.services import StoreService
from src.validators import (
    StoreCreate,
    StoreListResponse,
    StoreResponse,
    StoreStatsResponse,
    StoreUpdate,
)


class StoreController:
    """Store controller."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize store controller."""
        store_repo: StoreRepository = StoreRepository(db)
        self.store_service: StoreService = StoreService(store_repo)

    async def get_stores(
        self, page: int, limit: int, search: Optional[str], is_active: Optional[bool]
    ) -> StoreListResponse:
        """Get stores."""
        return await self.store_service.get_stores(page, limit, search, is_active)

    async def get_store(self, store_id: int) -> StoreResponse:
        """Get store."""
        return await self.store_service.get_store(store_id)

    async def create_store(self, store_data: StoreCreate) -> StoreResponse:
        """Create store."""
        return await self.store_service.create_store(store_data)

    async def update_store(
        self, store_id: int, store_data: StoreUpdate
    ) -> StoreResponse:
        """Update store."""
        return await self.store_service.update_store(store_id, store_data)

    async def delete_store(self, store_id: int) -> None:
        """Delete store."""
        await self.store_service.delete_store(store_id)

    async def get_store_stats(self, store_id: int) -> StoreStatsResponse:
        """Get store stats."""
        return await self.store_service.get_store_stats(store_id)
