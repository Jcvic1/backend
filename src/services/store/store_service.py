from typing import Optional

from src.repositories import StoreRepository
from src.validators import (
    StoreCreate,
    StoreListResponse,
    StoreResponse,
    StoreStatsResponse,
    StoreUpdate,
)


class StoreService:
    """Store service."""

    def __init__(self, store_repository: StoreRepository) -> None:
        """Initialize store service."""
        self.store_repo: StoreRepository = store_repository

    async def get_stores(
        self, page: int, limit: int, search: Optional[str], is_active: Optional[bool]
    ) -> StoreListResponse:
        """Get stores."""
        try:
            data = await self.store_repo.get_paginated_stores(
                page, limit, search, is_active
            )
            return StoreListResponse(
                stores=[StoreResponse(**store.to_dict()) for store in data["stores"]],
                total=data["pagination"]["total"],
            )
        except Exception as e:
            raise Exception(f"Failed to get stores: {str(e)}") from e

    async def get_store(self, store_id: int) -> StoreResponse:
        """Get store."""
        try:
            store = await self.store_repo.get_by_id(store_id)
            if not store:
                raise Exception("Store not found")
            return StoreResponse(**store.to_dict())
        except Exception as e:
            raise Exception(f"Failed to get store: {str(e)}") from e

    async def create_store(self, store_data: StoreCreate) -> StoreResponse:
        """Create store."""
        try:
            store_dict = store_data.model_dump()
            store = await self.store_repo.create(store_dict)
            return StoreResponse(**store.to_dict())
        except Exception as e:
            raise Exception(f"Failed to create store: {str(e)}") from e

    async def update_store(
        self, store_id: int, store_data: StoreUpdate
    ) -> StoreResponse:
        """Update store."""
        try:
            store = await self.store_repo.get_by_id(store_id)
            if not store:
                raise Exception("Store not found")

            update_data = store_data.model_dump(exclude_unset=True)
            updated_store = await self.store_repo.update(store_id, update_data)
            return StoreResponse(**updated_store.to_dict())
        except Exception as e:
            raise Exception(f"Failed to update store: {str(e)}") from e

    async def delete_store(self, store_id: int) -> None:
        """Delete store."""
        try:
            store = await self.store_repo.get_by_id(store_id)
            if not store:
                raise Exception("Store not found")
            await self.store_repo.delete(store_id)
        except Exception as e:
            raise Exception(f"Failed to delete store: {str(e)}") from e

    async def get_store_stats(self, store_id: int) -> StoreStatsResponse:
        """Get store stats."""
        try:
            stats = await self.store_repo.get_store_stats(store_id)
            return StoreStatsResponse(**stats)
        except Exception as e:
            raise Exception(f"Failed to get store stats: {str(e)}") from e
