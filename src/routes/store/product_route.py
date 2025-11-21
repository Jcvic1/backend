from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.config.database import get_db
from src.controllers import ProductController
from src.middleware.auth_middleware import get_current_user
from src.middleware.permission_middleware import require_store_permission
from src.validators import (
    ProductCreate,
    ProductListResponse,
    ProductResponse,
    ProductSearchRequest,
    ProductUpdate,
    UserResponse,
)

router = APIRouter()


@router.get("/{store_id}/products", response_model=ProductListResponse)
async def get_products(
    store_id: int,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    search: Optional[str] = None,
    category_id: Optional[int] = None,
    is_active: Optional[bool] = None,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ProductListResponse:
    """Get products."""

    await require_store_permission(db, current_user.id, store_id, "product.read"),
    controller = ProductController(db)
    return await controller.get_products(
        store_id, page, limit, search, category_id, is_active
    )


@router.get("/{store_id}/products/{product_id}", response_model=ProductResponse)
async def get_product(
    store_id: int,
    product_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ProductResponse:
    """Get product."""

    await require_store_permission(db, current_user.id, store_id, "product.read"),
    controller = ProductController(db)
    return await controller.get_product(store_id, product_id)


@router.post(
    "/{store_id}/products",
    status_code=status.HTTP_201_CREATED,
    response_model=ProductResponse,
)
async def create_product(
    store_id: int,
    product_data: ProductCreate,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ProductResponse:
    """Create product."""

    await require_store_permission(db, current_user.id, store_id, "product.create"),
    controller = ProductController(db)
    return await controller.create_product(store_id, product_data)


@router.put("/{store_id}/products/{product_id}", response_model=ProductResponse)
async def update_product(
    store_id: int,
    product_id: int,
    product_data: ProductUpdate,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ProductResponse:
    """Update product."""

    await require_store_permission(db, current_user.id, store_id, "product.update"),
    controller = ProductController(db)
    return await controller.update_product(store_id, product_id, product_data)


@router.delete(
    "/{store_id}/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT
)
async def delete_product(
    store_id: int,
    product_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete product."""

    await require_store_permission(db, current_user.id, store_id, "product.delete"),
    controller = ProductController(db)
    await controller.delete_product(store_id, product_id)


@router.post("/{store_id}/products/search", response_model=ProductListResponse)
async def search_products(
    store_id: int,
    search_request: ProductSearchRequest,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ProductListResponse:
    """Search products."""

    await require_store_permission(db, current_user.id, store_id, "product.read"),
    controller = ProductController(db)
    return await controller.search_products(store_id, search_request)
