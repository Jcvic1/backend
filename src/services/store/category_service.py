from typing import Optional

from src.repositories import CategoryRepository
from src.validators import (
    CategoryCreate,
    CategoryListResponse,
    CategoryResponse,
    CategoryUpdate,
)


class CategoryService:
    """Category service."""

    def __init__(self, category_repository: CategoryRepository) -> None:
        """Initialize category service."""
        self.category_repo: CategoryRepository = category_repository

    async def get_categories(
        self,
        store_id: int,
        page: int,
        limit: int,
        search: Optional[str],
        is_active: Optional[bool],
    ) -> CategoryListResponse:
        """Get categories."""
        try:
            data = await self.category_repo.get_paginated_categories(
                store_id, page, limit, search, is_active
            )
            return CategoryListResponse(
                categories=[
                    CategoryResponse(**category.to_dict())
                    for category in data["categories"]
                ],
                total=data["pagination"]["total"],
            )
        except Exception as e:
            raise Exception(f"Failed to get categories: {str(e)}") from e

    async def get_category(self, store_id: int, category_id: int) -> CategoryResponse:
        """Get category."""
        try:
            category = await self.category_repo.get_by_id(store_id, category_id)
            if not category:
                raise Exception("Category not found")
            return CategoryResponse(**category.to_dict())
        except Exception as e:
            raise Exception(f"Failed to get category: {str(e)}") from e

    async def create_category(
        self, store_id: int, category_data: CategoryCreate
    ) -> CategoryResponse:
        """Create category."""
        try:
            category_dict = category_data.model_dump()
            category_dict["store_id"] = store_id
            category = await self.category_repo.create(category_dict)
            return CategoryResponse(**category.to_dict())
        except Exception as e:
            raise Exception(f"Failed to create category: {str(e)}") from e

    async def update_category(
        self, store_id: int, category_id: int, category_data: CategoryUpdate
    ) -> CategoryResponse:
        """Update category."""
        try:
            category = await self.category_repo.get_by_id(store_id, category_id)
            if not category:
                raise Exception("Category not found")

            update_data = category_data.model_dump(exclude_unset=True)
            updated_category = await self.category_repo.update(
                store_id, category_id, update_data
            )
            return CategoryResponse(**updated_category.to_dict())
        except Exception as e:
            raise Exception(f"Failed to update category: {str(e)}") from e

    async def delete_category(self, store_id: int, category_id: int) -> None:
        """Delete category."""
        try:
            category = await self.category_repo.get_by_id(store_id, category_id)
            if not category:
                raise Exception("Category not found")
            await self.category_repo.delete(store_id, category_id)
        except Exception as e:
            raise Exception(f"Failed to delete category: {str(e)}") from e
