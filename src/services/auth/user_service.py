from datetime import datetime
from typing import Any, Dict

import bcrypt
from fastapi.exceptions import RequestValidationError
from passlib.context import CryptContext

from src.config.environment import settings
from src.core.jwt import JWTManager
from src.models import User
from src.repositories import UserRepository
from src.validators.auth_validator import (
    AdminStatsResponse,
    AuthResponse,
    ChangePassword,
    MessageResponse,
    TokenData,
    UserLogin,
    UserRegister,
    UserResponse,
    UserUpdate,
)


class UserService:
    """Authentication service."""

    def __init__(
        self, user_repository: UserRepository, jwt_manager: JWTManager
    ) -> None:
        """Initialize auth service with dependencies."""
        self.user_repository: UserRepository = user_repository
        self.jwt_manager: JWTManager = jwt_manager
        self.pwd_context: CryptContext = CryptContext(
            schemes=["bcrypt"], deprecated="auto"
        )

    async def register(self, user_data: UserRegister) -> AuthResponse:
        """Register new user."""
        existing_user: User | None = await self.user_repository.get_by_email(
            user_data.email
        )

        if existing_user:
            raise RequestValidationError(
                "User already exists with this email"
            ) from None

        if user_data.password != user_data.confirm_password:
            raise RequestValidationError(
                "Password and confirmation do not match"
            ) from None

        user_dict = user_data.model_dump(exclude={"password", "confirm_password"})
        user_dict["password_hash"] = self._hash_password(user_data.password)

        newuser: User = await self.user_repository.create(user_dict)

        tokens = self._generate_tokens(newuser)
        newuser.sessions.append(tokens.access_token)

        await self.user_repository.update(
            newuser.id,
            {"sessions": newuser.sessions, "max_session": settings.MAX_SESSION},
        )

        return AuthResponse(user=UserResponse(**newuser.to_dict()), tokens=tokens)

    async def login(
        self, credentials: UserLogin, as_admin: bool = False
    ) -> AuthResponse:
        """Authenticate user login."""
        user: User | None = await self.user_repository.get_by_email(credentials.email)

        if not as_admin and credentials.password:
            if not user or not user.is_active:
                raise RequestValidationError("Invalid credentials") from None

            if not self._check_password(credentials.password, user.password_hash):
                raise RequestValidationError("Invalid credentials") from None

            if user.max_session and len(user.sessions) >= user.max_session:
                raise RequestValidationError("Max sessions exceeded") from None

        tokens: TokenData = self._generate_tokens(user)
        user.sessions.append(tokens.access_token)

        await self.user_repository.update(
            user.id, {"sessions": user.sessions, "last_login": datetime.utcnow()}
        )

        return AuthResponse(user=UserResponse(**user.to_dict()), tokens=tokens)

    async def logout(self, user_id: int, access_token: str) -> None:
        """Remove specific token from user's active sessions."""
        user: User | None = await self.user_repository.get_by_id(user_id)

        if not user:
            raise RequestValidationError("User not found") from None

        if access_token in user.sessions:
            user.sessions.remove(access_token)

            await self.user_repository.update(user_id, {"sessions": user.sessions})

    async def logout_all(self, user_id: int) -> None:
        """Logout from all devices."""
        await self.user_repository.update(user_id, {"sessions": []})

    async def refresh_token(self, refresh_token: str) -> TokenData:
        """Refresh access token."""
        try:
            payload: Dict[str, Any] = self.jwt_manager.verify_refresh_token(
                refresh_token
            )

            user_id: int = payload.get("id")
            user: User | None = await self.user_repository.get_by_id(user_id)

            if not user or not user.is_active:
                raise RequestValidationError("Invalid token") from None

            tokens: TokenData = self._generate_tokens(user)
            return tokens
        except Exception as e:
            raise RequestValidationError("Invalid refresh token") from e

    async def get_user(self, user_id: int) -> UserResponse:
        """Get user."""
        user: User | None = await self.user_repository.get_by_id(user_id)

        if not user:
            raise RequestValidationError("User not found") from None

        return UserResponse(**user.to_dict())

    async def update_user(self, user_id: int, update_data: UserUpdate) -> UserResponse:
        """Update user."""
        update_data_dict = update_data.model_dump(exclude_unset=True)
        # First check if user exists
        user = await self.user_repository.get_by_id(user_id)
        if not user:
            raise RequestValidationError("User not found") from None

        if "email" in update_data_dict and update_data_dict["email"] != user.email:
            existing_user = await self.user_repository.get_by_email(
                update_data_dict["email"]
            )

            if existing_user:
                raise RequestValidationError("Email already in use") from None

        updated_user = await self.user_repository.update(user_id, update_data_dict)

        if not updated_user:
            raise RequestValidationError("User update unsuccessful") from None

        return UserResponse(**updated_user.to_dict())

    async def change_password(
        self, user_id: int, password_data: ChangePassword
    ) -> MessageResponse:
        """Change user password."""
        user: User | None = await self.user_repository.get_by_id(user_id)

        if not self._check_password(password_data.current_password, user.password_hash):
            raise RequestValidationError("Current password is incorrect") from None

        new_hash: str = self._hash_password(password_data.new_password)
        await self.user_repository.update_password(user_id, new_hash)

        return MessageResponse(message="Password updated successfully")

    async def delete_user(self, user_id: int) -> None:
        """Soft delete user."""
        await self.user_repository.update(user_id, {"is_active": False})
        await self.user_repository.update(user_id, {"sessions": []})

    async def admin_get_stats(self) -> AdminStatsResponse:
        """Admin: Get system statistics."""
        # Get basic stats
        total_users = await self.user_repository.get_count()
        active_users = await self.user_repository.get_count(is_active=True)
        admin_users = await self.user_repository.get_count(role="admin")

        # Get recent signups (last 7 days)
        recent_signups = await self.user_repository.get_recent_signups(days=7)

        # Get user growth data (last 30 days)
        user_growth = await self.user_repository.get_user_growth(days=30)

        return AdminStatsResponse(
            total_users=total_users,
            active_users=active_users,
            admin_users=admin_users,
            recent_signups=[UserResponse(**user.to_dict()) for user in recent_signups],
            user_growth=user_growth,
        )

    def _generate_tokens(self, user: User) -> TokenData:
        """Generate access and refresh tokens."""
        access_token: str = self.jwt_manager.create_access_token(
            {"id": user.id, "email": user.email}
        )
        refresh_token: str = self.jwt_manager.create_refresh_token({"id": user.id})
        return TokenData(
            access_token=access_token, refresh_token=refresh_token, token_type="Bearer"
        )

    def _hash_password(self, password: str) -> str:
        """Generate password hash."""
        salt = bcrypt.gensalt()
        hashed_password = bcrypt.hashpw(password.encode("utf-8"), salt)
        return hashed_password.decode("utf-8")

    def _check_password(self, password: str, hash: str) -> bool:
        """Check password hash."""
        return bcrypt.checkpw(password.encode("utf-8"), hash.encode("utf-8"))
