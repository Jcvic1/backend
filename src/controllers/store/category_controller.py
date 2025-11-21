from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from src.repositories import CategoryRepository
from src.services import CategoryService
from src.validators import (
    CategoryCreate,
    CategoryListResponse,
    CategoryResponse,
    CategoryUpdate,
)


class CategoryController:
    """Category controller."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize category controller."""
        category_repo: CategoryRepository = CategoryRepository(db)
        self.category_service: CategoryService = CategoryService(category_repo)

    async def get_categories(
        self,
        store_id: int,
        page: int,
        limit: int,
        search: Optional[str] = None,
        is_active: Optional[bool] = None,
    ) -> CategoryListResponse:
        """Get categories."""
        return await self.category_service.get_categories(
            store_id, page, limit, search, is_active
        )

    async def get_category(self, store_id: int, category_id: int) -> CategoryResponse:
        """Get category."""
        return await self.category_service.get_category(store_id, category_id)

    async def create_category(
        self, store_id: int, category_data: CategoryCreate
    ) -> CategoryResponse:
        """Create category."""
        return await self.category_service.create_category(store_id, category_data)

    async def update_category(
        self, store_id: int, category_id: int, category_data: CategoryUpdate
    ) -> CategoryResponse:
        """Update category."""
        return await self.category_service.update_category(
            store_id, category_id, category_data
        )

    async def delete_category(self, store_id: int, category_id: int) -> None:
        """Delete category."""
        await self.category_service.delete_category(store_id, category_id)
