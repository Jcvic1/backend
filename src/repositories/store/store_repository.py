from typing import Any, Dict, List, Optional

from sqlalchemy import and_, delete, func, or_, select, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Category, Order, Product, Resource, Store


class StoreRepository:
    """Store data repository."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize repository with database session."""
        self.db: AsyncSession = db

    async def get_by_id(self, store_id: int) -> Optional[Store]:
        """Get store by ID."""
        try:
            stmt = select(Store).where(Store.id == store_id)
            result = await self.db.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_by_identifier(self, identifier: str) -> Optional[Store]:
        """Get store by identifier."""
        try:
            stmt = select(Store).where(Store.identifier == identifier)
            result = await self.db.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def create(self, store_data: Dict[str, Any]) -> Store:
        """Create store."""
        try:
            resource_data = {
                "type": store_data.pop("type"),
                "identifier": store_data.pop("identifier"),
                "name": store_data.pop("name"),
                "description": store_data.pop("description", None),
                "is_active": store_data.pop("is_active", True),
            }

            resource = Resource(**resource_data)
            self.db.add(resource)
            await self.db.flush()

            store_data["resource_id"] = resource.id
            store = Store(**store_data)
            self.db.add(store)
            await self.db.commit()
            await self.db.refresh(store)
            return store
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def update(
        self, store_id: int, update_data: Dict[str, Any]
    ) -> Optional[Store]:
        """Update store."""
        try:
            store = await self.get_by_id(store_id)
            if not store:
                return None

            resource_updates = {}
            store_updates = {}

            resource_fields = ["identifier", "name", "description", "is_active"]
            for key, value in update_data.items():
                if key in resource_fields:
                    resource_updates[key] = value
                else:
                    store_updates[key] = value

            if resource_updates:
                await self.db.execute(
                    update(Resource)
                    .where(Resource.id == store.resource_id)
                    .values(**resource_updates)
                )

            if store_updates:
                await self.db.execute(
                    update(Store).where(Store.id == store_id).values(**store_updates)
                )
            await self.db.commit()
            return await self.get_by_id(store_id)
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def delete(self, store_id: int) -> bool:
        """Delete store."""
        try:
            stmt = delete(Store).where(Store.id == store_id)
            result = await self.db.execute(stmt)
            await self.db.commit()
            return result.rowcount > 0
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_paginated_stores(
        self,
        page: int,
        limit: int,
        search: Optional[str] = None,
        is_active: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Get paginated stores."""
        try:
            stmt = select(Store)

            if search:
                stmt = stmt.where(
                    or_(
                        Store.name.ilike(f"%{search}%"),
                        Store.identifier.ilike(f"%{search}%"),
                    )
                )

            if is_active is not None:
                stmt = stmt.where(Store.is_active == is_active)

            count_stmt = select(func.count()).select_from(stmt.subquery())
            total_result = await self.db.execute(count_stmt)
            total = total_result.scalar_one() or 0

            offset = (page - 1) * limit
            stmt = stmt.offset(offset).limit(limit)

            result = await self.db.execute(stmt)
            stores = result.scalars().all()

            return {
                "stores": stores,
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

    async def get_store_stats(self, store_id: int) -> Dict[str, Any]:
        """Get store stats."""
        try:
            product_count = await self.db.execute(
                select(func.count(Product.id)).where(Product.store_id == store_id)
            )
            category_count = await self.db.execute(
                select(func.count(Category.id)).where(Category.store_id == store_id)
            )
            order_count = await self.db.execute(
                select(func.count(Order.id)).where(Order.store_id == store_id)
            )
            active_products = await self.db.execute(
                select(func.count(Product.id)).where(
                    and_(Product.store_id == store_id, Product.is_active == True)
                )
            )

            return {
                "store_id": store_id,
                "total_products": product_count.scalar_one() or 0,
                "active_products": active_products.scalar_one() or 0,
                "total_categories": category_count.scalar_one() or 0,
                "total_orders": order_count.scalar_one() or 0,
            }
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_all_stores(self) -> List[Store]:
        """Get all stores."""
        try:
            stmt = select(Store).where(Store.is_active == True)
            result = await self.db.execute(stmt)
            return result.scalars().all()
        except SQLAlchemyError:
            await self.db.rollback()
            raise
