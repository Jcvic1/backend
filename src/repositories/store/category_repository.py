from typing import Any, Dict, List, Optional

from sqlalchemy import and_, delete, func, or_, select, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.models import Category, Product


class CategoryRepository:
    """Category data repository."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize repository with database session."""
        self.db: AsyncSession = db

    async def get_by_id(self, store_id: int, category_id: int) -> Optional[Category]:
        """Get category by ID."""
        try:
            stmt = select(Category).where(
                and_(Category.id == category_id, Category.store_id == store_id)
            )
            result = await self.db.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_by_slug(self, store_id: int, slug: str) -> Optional[Category]:
        """Get category by slug."""
        try:
            stmt = select(Category).where(
                and_(Category.slug == slug, Category.store_id == store_id)
            )
            result = await self.db.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def create(self, category_data: Dict[str, Any]) -> Category:
        """Create category."""
        try:
            category = Category(**category_data)
            self.db.add(category)
            await self.db.commit()
            await self.db.refresh(category)
            return category
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def update(
        self, store_id: int, category_id: int, update_data: Dict[str, Any]
    ) -> Optional[Category]:
        """Update category."""
        try:
            stmt = (
                update(Category)
                .where(and_(Category.id == category_id, Category.store_id == store_id))
                .values(**update_data)
            )
            await self.db.execute(stmt)
            await self.db.commit()
            return await self.get_by_id(store_id, category_id)
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def delete(self, store_id: int, category_id: int) -> bool:
        """Delete category."""
        try:
            stmt = delete(Category).where(
                and_(Category.id == category_id, Category.store_id == store_id)
            )
            result = await self.db.execute(stmt)
            await self.db.commit()
            return result.rowcount > 0
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_paginated_categories(
        self,
        store_id: int,
        page: int,
        limit: int,
        search: Optional[str] = None,
        is_active: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Get paginated categories."""
        try:
            stmt = select(Category).where(Category.store_id == store_id)

            if search:
                stmt = stmt.where(
                    or_(
                        Category.name.ilike(f"%{search}%"),
                        Category.slug.ilike(f"%{search}%"),
                    )
                )

            if is_active is not None:
                stmt = stmt.where(Category.is_active == is_active)

            stmt = stmt.options(
                selectinload(Category.children),
                selectinload(Category.products),
                selectinload(Category.store),
            )

            count_stmt = select(func.count()).select_from(stmt.subquery())
            total_result = await self.db.execute(count_stmt)
            total = total_result.scalar_one() or 0

            offset = (page - 1) * limit
            stmt = (
                stmt.offset(offset)
                .limit(limit)
                .order_by(Category.sort_order, Category.name)
            )

            result = await self.db.execute(stmt)
            categories = result.scalars().all()

            return {
                "categories": categories,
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

    async def get_child_categories(
        self, store_id: int, parent_id: int
    ) -> List[Category]:
        """Get child categories."""
        try:
            stmt = (
                select(Category)
                .where(
                    and_(Category.store_id == store_id, Category.parent_id == parent_id)
                )
                .order_by(Category.sort_order, Category.name)
            )
            result = await self.db.execute(stmt)
            return result.scalars().all()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_root_categories(self, store_id: int) -> List[Category]:
        """Get root categories."""
        try:
            stmt = (
                select(Category)
                .where(and_(Category.store_id == store_id, Category.parent_id == None))
                .order_by(Category.sort_order, Category.name)
            )
            result = await self.db.execute(stmt)
            return result.scalars().all()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_category_with_products_count(
        self, store_id: int, category_id: int
    ) -> Dict[str, Any]:
        """Get category with products count."""
        try:
            category = await self.get_by_id(store_id, category_id)
            if not category:
                return {}

            product_count = await self.db.execute(
                select(func.count(Product.id)).where(
                    and_(
                        Product.store_id == store_id, Product.category_id == category_id
                    )
                )
            )

            return {
                "category": category,
                "product_count": product_count.scalar_one() or 0,
            }
        except SQLAlchemyError:
            await self.db.rollback()
            raise
