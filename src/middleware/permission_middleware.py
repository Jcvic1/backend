from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.config.database import get_db
from src.core.permission_checker import PermissionChecker


async def require_permission(
    db: AsyncSession, user_id: int, permission_code: str
) -> None:
    """Check if current user has global permission.

    Args:
        db: Database session
        user_id: Authenticated user_id from dependency
        permission_code: Permission code to check

    Raises:
        HTTPException: 403 if permission denied
    """

    checker = PermissionChecker(db)
    has_permission = await checker.has_global_permission(user_id, permission_code)

    if not has_permission:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Insufficient permissions: {permission_code}",
        )


async def require_store_permission(
    db: AsyncSession, user_id: int, store_id: int, permission_code: str
) -> None:
    """Check if current user has store permission.

    Args:
        db: Database session
        user_id: Authenticated user_id from dependency
        store_id: Store ID to check access for
        permission_code: Permission code to check

    Raises:
        HTTPException: 403 if permission denied
    """
    async for db in get_db():
        checker = PermissionChecker(db)
        has_permission = await checker.has_store_permission(
            user_id, permission_code, store_id
        )

        if not has_permission:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"No access to store {store_id}",
            )
        break
