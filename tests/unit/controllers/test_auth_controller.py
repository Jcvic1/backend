from unittest.mock import AsyncMock

import pytest

from src.controllers.auth.user_controller import UserController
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


class TestUserController:
    @pytest.fixture
    def mock_db(self) -> AsyncMock:
        """Mock database session."""
        return AsyncMock()

    @pytest.fixture
    def controller(self, mock_db: AsyncMock) -> UserController:
        """Create UserController instance for testing."""
        return UserController(mock_db)

    def _create_mock_user_response(self) -> UserResponse:
        """Create a UserResponse object for testing."""
        return UserResponse(
            id=1,
            email="test@example.com",
            first_name="John",
            last_name="Doe",
            is_active=True,
            max_session=5,
            created_at="2023-01-01T00:00:00",
        )

    def _create_mock_auth_response(self) -> AuthResponse:
        """Create an AuthResponse object for testing."""
        return AuthResponse(
            user=self._create_mock_user_response(),
            tokens=TokenData(
                access_token="access_token_123",
                refresh_token="refresh_token_123",
                token_type="bearer",
                expires_in=3600,
            ),
        )

    @pytest.mark.asyncio
    async def test_register_success(self, controller: UserController) -> None:
        """Test user registration success."""
        user_data = UserRegister(
            email="test@example.com",
            first_name="John",
            last_name="Doe",
            password="SecurePass123!",
            confirm_password="SecurePass123!",
        )
        mock_auth_response = self._create_mock_auth_response()
        controller.auth_service.register = AsyncMock(return_value=mock_auth_response)

        result: AuthResponse = await controller.register(user_data)

        assert isinstance(result, AuthResponse)
        assert result.user.email == "test@example.com"
        assert result.user.first_name == "John"
        controller.auth_service.register.assert_called_once_with(user_data)

    @pytest.mark.asyncio
    async def test_login_success(self, controller: UserController) -> None:
        """Test user login success."""
        credentials = UserLogin(email="test@example.com", password="SecurePass123!")
        mock_auth_response = self._create_mock_auth_response()
        controller.auth_service.login = AsyncMock(return_value=mock_auth_response)

        result: AuthResponse = await controller.login(credentials)

        assert isinstance(result, AuthResponse)
        assert result.user.email == "test@example.com"
        assert result.tokens.access_token == "access_token_123"
        controller.auth_service.login.assert_called_once_with(credentials)

    @pytest.mark.asyncio
    async def test_logout_success(self, controller: UserController) -> None:
        """Test user logout success."""
        user_id = 1
        access_token = "test_token"
        controller.auth_service.logout = AsyncMock()

        await controller.logout(user_id, access_token)

        controller.auth_service.logout.assert_called_once_with(user_id, access_token)

    @pytest.mark.asyncio
    async def test_refresh_token_success(self, controller: UserController) -> None:
        """Test refresh token success."""
        token_data = RefreshToken(refresh_token="refresh_token")
        mock_tokens = TokenData(
            access_token="new_access_token",
            refresh_token="new_refresh_token",
            token_type="bearer",
            expires_in=3600,
        )
        controller.auth_service.refresh_token = AsyncMock(return_value=mock_tokens)

        result: TokenData = await controller.refresh_token(token_data)

        assert isinstance(result, TokenData)
        assert result.access_token == "new_access_token"
        controller.auth_service.refresh_token.assert_called_once_with(token_data)

    @pytest.mark.asyncio
    async def test_get_user_success(self, controller: UserController) -> None:
        """Test get user success."""
        user_id = 1
        mock_user_response = self._create_mock_user_response()
        controller.auth_service.get_user = AsyncMock(return_value=mock_user_response)

        result: UserResponse = await controller.get_user(user_id)

        assert isinstance(result, UserResponse)
        assert result.email == "test@example.com"
        assert result.first_name == "John"
        controller.auth_service.get_user.assert_called_once_with(user_id)

    @pytest.mark.asyncio
    async def test_update_user_success(self, controller: UserController) -> None:
        """Test update user success."""
        user_id = 1
        update_data = UserUpdate(first_name="Jane")
        mock_user_response = UserResponse(
            id=1,
            email="test@example.com",
            first_name="Jane",  # Updated first name
            last_name="Doe",
            is_active=True,
            max_session=5,
            created_at="2023-01-01T00:00:00",
        )
        controller.auth_service.update_user = AsyncMock(return_value=mock_user_response)

        result: UserResponse = await controller.update_user(user_id, update_data)

        assert isinstance(result, UserResponse)
        assert result.first_name == "Jane"  # Should be updated
        controller.auth_service.update_user.assert_called_once_with(
            user_id, update_data
        )

    @pytest.mark.asyncio
    async def test_change_password_success(self, controller: UserController) -> None:
        """Test change password success."""
        user_id = 1
        password_data = ChangePassword(
            current_password="OldPass123!",
            new_password="NewPass123!",
            confirm_new_password="NewPass123!",
        )
        mock_message_response = MessageResponse(message="Password updated successfully")
        controller.auth_service.change_password = AsyncMock(
            return_value=mock_message_response
        )

        result: MessageResponse = await controller.change_password(
            user_id, password_data
        )

        assert isinstance(result, MessageResponse)
        assert result.message == "Password updated successfully"
        controller.auth_service.change_password.assert_called_once_with(
            user_id, password_data
        )

    @pytest.mark.asyncio
    async def test_delete_user_success(self, controller: UserController) -> None:
        """Test delete user success."""
        user_id = 1
        controller.auth_service.delete_user = AsyncMock()

        await controller.delete_user(user_id)

        controller.auth_service.delete_user.assert_called_once_with(user_id)
