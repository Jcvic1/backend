from typing import Optional

from src.repositories import ProductRepository
from src.validators import (
    ProductCreate,
    ProductListResponse,
    ProductResponse,
    ProductSearchRequest,
    ProductUpdate,
)


class ProductService:
    """Product service."""

    def __init__(self, product_repository: ProductRepository) -> None:
        """Initialize product service."""
        self.product_repo: ProductRepository = product_repository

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
        try:
            data = await self.product_repo.get_paginated_products(
                store_id, page, limit, search, category_id, is_active
            )
            return ProductListResponse(
                products=[
                    ProductResponse(**product.to_dict()) for product in data["products"]
                ],
                total=data["pagination"]["total"],
                filters={},
            )
        except Exception as e:
            raise Exception(f"Failed to get products: {str(e)}") from e

    async def get_product(self, store_id: int, product_id: int) -> ProductResponse:
        """Get product."""
        try:
            product = await self.product_repo.get_by_id(store_id, product_id)
            if not product:
                raise Exception("Product not found")
            return ProductResponse(**product.to_dict())
        except Exception as e:
            raise Exception(f"Failed to get product: {str(e)}") from e

    async def create_product(
        self, store_id: int, product_data: ProductCreate
    ) -> ProductResponse:
        """Create product."""
        try:
            product_dict = product_data.model_dump()
            product_dict["store_id"] = store_id
            product = await self.product_repo.create(product_dict)
            return ProductResponse(**product.to_dict())
        except Exception as e:
            raise Exception(f"Failed to create product: {str(e)}") from e

    async def update_product(
        self, store_id: int, product_id: int, product_data: ProductUpdate
    ) -> ProductResponse:
        """Update product."""
        try:
            product = await self.product_repo.get_by_id(store_id, product_id)
            if not product:
                raise Exception("Product not found")

            update_data = product_data.model_dump(exclude_unset=True)
            updated_product = await self.product_repo.update(
                store_id, product_id, update_data
            )
            return ProductResponse(**updated_product.to_dict())
        except Exception as e:
            raise Exception(f"Failed to update product: {str(e)}") from e

    async def delete_product(self, store_id: int, product_id: int) -> None:
        """Delete product."""
        try:
            product = await self.product_repo.get_by_id(store_id, product_id)
            if not product:
                raise Exception("Product not found")
            await self.product_repo.delete(store_id, product_id)
        except Exception as e:
            raise Exception(f"Failed to delete product: {str(e)}") from e

    async def search_products(
        self, store_id: int, search_request: ProductSearchRequest
    ) -> ProductListResponse:
        """Search products."""
        try:
            data = await self.product_repo.search_products(store_id, search_request)
            return ProductListResponse(
                products=[
                    ProductResponse(**product.to_dict()) for product in data["products"]
                ],
                total=data["pagination"]["total"],
            )
        except Exception as e:
            raise Exception(f"Failed to search products: {str(e)}") from e
