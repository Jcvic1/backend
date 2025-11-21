from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from src.repositories import ProductRepository
from src.services import ProductService
from src.validators import (
    ProductCreate,
    ProductListResponse,
    ProductResponse,
    ProductSearchRequest,
    ProductUpdate,
)


class ProductController:
    """Product controller."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize product controller."""
        product_repo: ProductRepository = ProductRepository(db)
        self.product_service: ProductService = ProductService(product_repo)

    async def get_products(
        self,
        store_id: int,
        page: int,
        limit: int,
        search: Optional[str],
        category_id: Optional[int],
        is_active: Optional[bool],
    ) -> ProductListResponse:
        """Get products."""
        return await self.product_service.get_products(
            store_id, page, limit, search, category_id, is_active
        )

    async def get_product(self, store_id: int, product_id: int) -> ProductResponse:
        """Get product."""
        return await self.product_service.get_product(store_id, product_id)

    async def create_product(
        self, store_id: int, product_data: ProductCreate
    ) -> ProductResponse:
        """Create product."""
        return await self.product_service.create_product(store_id, product_data)

    async def update_product(
        self, store_id: int, product_id: int, product_data: ProductUpdate
    ) -> ProductResponse:
        """Update product."""
        return await self.product_service.update_product(
            store_id, product_id, product_data
        )

    async def delete_product(self, store_id: int, product_id: int) -> None:
        """Delete product."""
        await self.product_service.delete_product(store_id, product_id)

    async def search_products(
        self, store_id: int, search_request: ProductSearchRequest
    ) -> ProductListResponse:
        """Search products."""
        return await self.product_service.search_products(store_id, search_request)
