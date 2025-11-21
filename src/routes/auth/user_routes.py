from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.config.database import get_db
from src.config.environment import settings
from src.controllers import UserController
from src.middleware.auth_middleware import get_access_token, get_current_user
from src.validators import (
    AuthResponse,
    ChangePassword,
    MessageResponse,
    RefreshToken,
    TokenData,
    UserLogin,
    UserRegister,
    UserResponse,
    UserUpdate,
)

router = APIRouter()


@router.post(
    "/register", status_code=status.HTTP_201_CREATED, response_model=AuthResponse
)
async def register(
    user_data: UserRegister, response: Response, db: AsyncSession = Depends(get_db)
) -> AuthResponse:
    """Register new user."""
    controller = UserController(db)
    auth_data = await controller.register(user_data)

    response.set_cookie(
        key="access_token",
        value=auth_data.tokens.access_token,
        httponly=True,
        secure=settings.ENVIRONMENT == "production",
        samesite="lax",
        domain=settings.COOKIE_DOMAIN,
        path=settings.COOKIE_PATH,
        max_age=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )

    response.set_cookie(
        key="refresh_token",
        value=auth_data.tokens.refresh_token,
        httponly=True,
        secure=settings.ENVIRONMENT == "production",
        samesite="lax",
        domain=settings.COOKIE_DOMAIN,
        path=settings.COOKIE_PATH,
        max_age=settings.JWT_REFRESH_TOKEN_EXPIRE_MINUTES * 60,
    )

    return auth_data


@router.post("/login", response_model=AuthResponse)
async def login(
    credentials: UserLogin, response: Response, db: AsyncSession = Depends(get_db)
) -> AuthResponse:
    """User login."""
    controller = UserController(db)
    auth_data = await controller.login(credentials)

    response.set_cookie(
        key="access_token",
        value=auth_data.tokens.access_token,
        httponly=True,
        secure=settings.ENVIRONMENT == "production",
        samesite="lax",
        domain=settings.COOKIE_DOMAIN,
        path=settings.COOKIE_PATH,
        max_age=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )

    response.set_cookie(
        key="refresh_token",
        value=auth_data.tokens.refresh_token,
        httponly=True,
        secure=settings.ENVIRONMENT == "production",
        samesite="lax",
        domain=settings.COOKIE_DOMAIN,
        path=settings.COOKIE_PATH,
        max_age=settings.JWT_REFRESH_TOKEN_EXPIRE_MINUTES * 60,
    )

    return auth_data


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    response: Response,
    current_user: UserResponse = Depends(get_current_user),
    access_token: str = Depends(get_access_token),
    db: AsyncSession = Depends(get_db),
) -> None:
    """User logout."""
    controller = UserController(db)
    await controller.logout(current_user.id, access_token)

    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")


@router.post("/logout_all", status_code=status.HTTP_204_NO_CONTENT)
async def logout_all(
    response: Response,
    current_user: UserResponse = Depends(get_current_user),
    access_token: str = Depends(get_access_token),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Logout from all devices."""
    controller = UserController(db)
    await controller.logout_all(current_user.id, access_token)

    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")


@router.post("/refresh-token", response_model=TokenData)
async def refresh_token(
    request: Request,
    response: Response,
    token_data: Optional[RefreshToken] = None,
    db: AsyncSession = Depends(get_db),
) -> TokenData:
    """Refresh access token."""
    controller = UserController(db)

    token = None
    if token_data and token_data.refresh_token:
        token = token_data.refresh_token
    elif request:
        token = request.cookies.get("refresh_token")

    if not token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Refresh token required"
        )

    new_tokens: TokenData = await controller.refresh_token(token)

    if response:
        response.set_cookie(
            key="access_token",
            value=new_tokens.access_token,
            httponly=True,
            secure=settings.ENVIRONMENT == "production",
            samesite="lax",
            domain=settings.COOKIE_DOMAIN,
            path=settings.COOKIE_PATH,
            max_age=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    return new_tokens


@router.get("/user", response_model=UserResponse)
async def get_user(
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> UserResponse:
    """Get current user."""
    controller = UserController(db)
    return await controller.get_user(current_user.id)


@router.put("/user", response_model=UserResponse)
async def update_user(
    user_data: UserUpdate,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> UserResponse:
    """Update current user."""
    controller = UserController(db)
    return await controller.update_user(current_user.id, user_data)


@router.put("/change-password", response_model=MessageResponse)
async def change_password(
    password_data: ChangePassword,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> MessageResponse:
    """Change password."""
    controller = UserController(db)
    return await controller.change_password(current_user.id, password_data)


@router.delete("/user", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    response: Response,
    current_user: UserResponse = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete current user."""
    controller = UserController(db)
    await controller.delete_user(current_user.id)

    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
