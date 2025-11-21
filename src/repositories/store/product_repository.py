from typing import Any, Dict, List, Optional

from sqlalchemy import and_, delete, func, or_, select, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Product
from src.validators import ProductSearchRequest


class ProductRepository:
    """Product data repository."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize repository with database session."""
        self.db: AsyncSession = db

    async def get_by_id(self, store_id: int, product_id: int) -> Optional[Product]:
        """Get product by ID."""
        try:
            stmt = select(Product).where(
                and_(Product.id == product_id, Product.store_id == store_id)
            )
            result = await self.db.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_by_sku(self, store_id: int, sku: str) -> Optional[Product]:
        """Get product by SKU."""
        try:
            stmt = select(Product).where(
                and_(Product.sku == sku, Product.store_id == store_id)
            )
            result = await self.db.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def create(self, product_data: Dict[str, Any]) -> Product:
        """Create product."""
        try:
            product = Product(**product_data)
            self.db.add(product)
            await self.db.commit()
            await self.db.refresh(product)
            return product
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def update(
        self, store_id: int, product_id: int, update_data: Dict[str, Any]
    ) -> Optional[Product]:
        """Update product."""
        try:
            stmt = (
                update(Product)
                .where(and_(Product.id == product_id, Product.store_id == store_id))
                .values(**update_data)
            )
            await self.db.execute(stmt)
            await self.db.commit()
            return await self.get_by_id(store_id, product_id)
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def delete(self, store_id: int, product_id: int) -> bool:
        """Delete product."""
        try:
            stmt = delete(Product).where(
                and_(Product.id == product_id, Product.store_id == store_id)
            )
            result = await self.db.execute(stmt)
            await self.db.commit()
            return result.rowcount > 0
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_paginated_products(
        self,
        store_id: int,
        page: int,
        limit: int,
        search: Optional[str] = None,
        category_id: Optional[int] = None,
        is_active: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Get paginated products."""
        try:
            stmt = select(Product).where(Product.store_id == store_id)

            if search:
                stmt = stmt.where(
                    or_(
                        Product.name.ilike(f"%{search}%"),
                        Product.sku.ilike(f"%{search}%"),
                        Product.description.ilike(f"%{search}%"),
                    )
                )

            if category_id:
                stmt = stmt.where(Product.category_id == category_id)

            if is_active is not None:
                stmt = stmt.where(Product.is_active == is_active)

            count_stmt = select(func.count()).select_from(stmt.subquery())
            total_result = await self.db.execute(count_stmt)
            total = total_result.scalar_one() or 0

            offset = (page - 1) * limit
            stmt = stmt.offset(offset).limit(limit)

            result = await self.db.execute(stmt)
            products = result.scalars().all()

            return {
                "products": products,
                "pagination": {
                    "page": page,
                    "limit": limit,
                    "total": total,
                    "total_pages": (total + limit - 1) // limit if limit > 0 else 0,
                },
            }
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def search_products(
        self, store_id: int, search_request: ProductSearchRequest
    ) -> Dict[str, Any]:
        """Search products."""
        try:
            stmt = select(Product).where(Product.store_id == store_id)

            if search_request.query:
                stmt = stmt.where(
                    or_(
                        Product.name.ilike(f"%{search_request.query}%"),
                        Product.sku.ilike(f"%{search_request.query}%"),
                        Product.description.ilike(f"%{search_request.query}%"),
                    )
                )

            if search_request.category_id:
                stmt = stmt.where(Product.category_id == search_request.category_id)

            if search_request.min_price is not None:
                stmt = stmt.where(Product.price >= search_request.min_price)

            if search_request.max_price is not None:
                stmt = stmt.where(Product.price <= search_request.max_price)

            if search_request.is_active is not None:
                stmt = stmt.where(Product.is_active == search_request.is_active)

            count_stmt = select(func.count()).select_from(stmt.subquery())
            total_result = await self.db.execute(count_stmt)
            total = total_result.scalar_one() or 0

            offset = (search_request.page - 1) * search_request.per_page
            stmt = stmt.offset(offset).limit(search_request.per_page)

            if search_request.sort_by == "price":
                if search_request.sort_order == "desc":
                    stmt = stmt.order_by(Product.price.desc())
                else:
                    stmt = stmt.order_by(Product.price.asc())
            elif search_request.sort_by == "created_at":
                if search_request.sort_order == "desc":
                    stmt = stmt.order_by(Product.created_at.desc())
                else:
                    stmt = stmt.order_by(Product.created_at.asc())
            else:
                if search_request.sort_order == "desc":
                    stmt = stmt.order_by(Product.name.desc())
                else:
                    stmt = stmt.order_by(Product.name.asc())

            result = await self.db.execute(stmt)
            products = result.scalars().all()

            return {
                "products": products,
                "pagination": {
                    "page": search_request.page,
                    "limit": search_request.per_page,
                    "total": total,
                    "total_pages": (
                        (total + search_request.per_page - 1) // search_request.per_page
                        if search_request.per_page > 0
                        else 0
                    ),
                },
            }
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_products_by_category(
        self, store_id: int, category_id: int
    ) -> List[Product]:
        """Get products by category."""
        try:
            stmt = select(Product).where(
                and_(Product.store_id == store_id, Product.category_id == category_id)
            )
            result = await self.db.execute(stmt)
            return result.scalars().all()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_low_stock_products(self, store_id: int) -> List[Product]:
        """Get low stock products."""
        try:
            from src.models.store.inventory import Inventory

            stmt = (
                select(Product)
                .join(Inventory)
                .where(
                    and_(
                        Product.store_id == store_id,
                        Inventory.quantity <= Inventory.low_stock_threshold,
                    )
                )
            )
            result = await self.db.execute(stmt)
            return result.scalars().all()
        except SQLAlchemyError:
            await self.db.rollback()
            raise
