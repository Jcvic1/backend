from collections.abc import Callable
from typing import Optional

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from src.config.database import get_db
from src.core.jwt import jwt_manager
from src.models import User
from src.repositories.auth.user_repository import UserRepository
from src.utils.logger import logger

security = HTTPBearer(auto_error=False)


async def get_token_from_request(request: Request) -> Optional[str]:
    """
    Extract token from either:
    1. Authorization header (Bearer token)
    2. Cookie (web authentication)
    """
    # Try Authorization header first
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        return auth_header.replace("Bearer ", "")

    # Try cookie for web authentication
    token = request.cookies.get("access_token")
    if token:
        return token

    return None


async def get_current_user(
    request: Request = None,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Get current user from JWT token (supports both header and cookie)."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials or session expired",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        # Get token from either header or cookie
        token = None
        if credentials and credentials.credentials:
            token = credentials.credentials  # From Authorization header
        elif request:
            token = await get_token_from_request(request)  # From cookie

        if not token:
            raise credentials_exception

        # Verify token
        payload = jwt_manager.verify_token(token)
        user_id = payload.get("id")

        if user_id is None:
            raise credentials_exception

        user_repo = UserRepository(db)
        user = await user_repo.get_by_id(user_id)

        if user is None or not user.is_active:
            raise credentials_exception

        if hasattr(user, "sessions") and token not in user.sessions:
            raise credentials_exception

        return user

    except Exception as e:
        logger.error(f"Authentication error in get_current_user: {e}")
        raise credentials_exception from e


async def get_access_token(
    request: Request = None,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
) -> str:
    """Get current user JWT access token (supports both header and cookie)."""
    token = None
    if credentials and credentials.credentials:
        token = credentials.credentials
    elif request:
        token = await get_token_from_request(request)

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No authentication token provided",
        )

    return token


def require_roles(allowed_roles: list) -> Callable[[User], User]:
    """Require specific roles for endpoint access."""

    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions"
            )
        return current_user

    return role_checker
