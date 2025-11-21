from typing import List

from sqlalchemy.ext.asyncio import AsyncSession

from src.repositories import (
    AdminRepository,
    ResourceRepository,
    RoleRepository,
    StoreRepository,
)


class PermissionChecker:
    """Permission checker for route authorization."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize permission checker.

        Args:
            db: Database session
        """
        self.db = db
        self.admin_repo = AdminRepository(db)
        self.role_repo = RoleRepository(db)
        self.resource_repo = ResourceRepository(db)
        self.store_repo = StoreRepository(db)

    async def has_global_permission(self, user_id: int, permission_code: str) -> bool:
        """Check if user has global permission.

        Args:
            user_id: User ID to check
            permission_code: Permission code to verify

        Returns:
            bool: True if user has permission
        """
        user_roles = await self.admin_repo.get_user_roles(user_id)

        for user_role in user_roles:
            if user_role.resource_id is None:
                role_permissions = await self.role_repo.get_role_permissions(
                    user_role.role_id
                )
                if any(perm.code == permission_code for perm in role_permissions):
                    return True

        return False

    async def has_store_permission(
        self, user_id: int, permission_code: str, store_id: int
    ) -> bool:
        """Check if user has permission for specific store.

        Args:
            user_id: User ID to check
            permission_code: Permission code to verify
            store_id: Store ID to check access for

        Returns:
            bool: True if user has store permission
        """
        # Get store and its resource
        store = await self.store_repo.get_by_id(store_id)
        if not store or not store.resource_id:
            return False

        user_roles = await self.admin_repo.get_user_roles(user_id)

        for user_role in user_roles:
            # Check if role has the permission
            role_permissions = await self.role_repo.get_role_permissions(
                user_role.role_id
            )
            has_role_permission = any(
                perm.code == permission_code for perm in role_permissions
            )

            if not has_role_permission:
                continue

            # Check resource context
            if user_role.resource_id is None:
                # Global role - access to all stores
                return True
            elif user_role.resource_id == store.resource_id:
                # Direct store resource match
                return True

        return False

    async def get_user_store_permissions(
        self, user_id: int, store_id: int
    ) -> List[str]:
        """Get all permissions user has for a store.

        Args:
            user_id: User ID
            store_id: Store ID

        Returns:
            List[str]: Permission codes for the store
        """
        store = await self.store_repo.get_by_id(store_id)
        if not store or not store.resource_id:
            return []

        user_roles = await self.admin_repo.get_user_roles(user_id)
        permissions = []

        for user_role in user_roles:
            if (
                user_role.resource_id is None
                or user_role.resource_id == store.resource_id
            ):
                role_permissions = await self.role_repo.get_role_permissions(
                    user_role.role_id
                )
                permissions.extend([perm.code for perm in role_permissions])

        return list(set(permissions))
