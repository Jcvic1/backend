from sqlalchemy.ext.asyncio import AsyncSession

from src.core.jwt import JWTManager
from src.repositories.auth.user_repository import UserRepository
from src.services import UserService
from src.validators.auth_validator import (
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


class UserController:
    """Authentication controller for user management and authentication."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize auth controller with database session."""
        user_repo: UserRepository = UserRepository(db)
        jwt_manager: JWTManager = JWTManager()
        self.auth_service: UserService = UserService(user_repo, jwt_manager)

    async def register(self, user_data: UserRegister) -> AuthResponse:
        """Handle user registration and return authentication tokens."""
        return await self.auth_service.register(user_data)

    async def login(self, credentials: UserLogin) -> AuthResponse:
        """Handle user login and return authentication tokens."""
        return await self.auth_service.login(credentials)

    async def logout(self, user_id: int, access_token: str) -> None:
        """Handle user session logout by invalidating the token."""
        await self.auth_service.logout(user_id, access_token)

    async def logout_all(self, user_id: int, access_token: str) -> None:
        """Handle logout from all user sessions by invalidating all tokens."""
        await self.auth_service.logout(user_id, access_token)

    async def refresh_token(self, token_data: RefreshToken) -> TokenData:
        """Handle token refresh and return new access token."""
        return await self.auth_service.refresh_token(token_data)

    async def get_user(self, user_id: int) -> UserResponse:
        """Get user profile information."""
        return await self.auth_service.get_user(user_id)

    async def update_user(self, user_id: int, update_data: UserUpdate) -> UserResponse:
        """Update user profile information."""
        return await self.auth_service.update_user(user_id, update_data)

    async def change_password(
        self, user_id: int, password_data: ChangePassword
    ) -> MessageResponse:
        """Change user password with verification of current password."""
        return await self.auth_service.change_password(user_id, password_data)

    async def delete_user(self, user_id: int) -> None:
        """Soft delete user account (mark as deleted without permanent removal)."""
        await self.auth_service.delete_user(user_id)
