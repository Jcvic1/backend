from datetime import datetime
from unittest.mock import AsyncMock, MagicMock

import pytest

from src.services.auth.user_service import UserService
from src.validators import (
    AuthResponse,
    ChangePassword,
    TokenData,
    UserLogin,
    UserRegister,
    UserResponse,
    UserUpdate,
)


class TestUserService:
    @pytest.fixture
    def mock_user_repo(self) -> AsyncMock:
        """Mock user repository."""
        return AsyncMock()

    @pytest.fixture
    def mock_jwt_manager(self) -> MagicMock:
        """Mock JWT manager."""
        return MagicMock()

    @pytest.fixture
    def service(
        self, mock_user_repo: AsyncMock, mock_jwt_manager: MagicMock
    ) -> UserService:
        """Create UserService instance for testing."""
        return UserService(mock_user_repo, mock_jwt_manager)

    def _create_mock_user(self) -> MagicMock:
        """Create a mock user with all required fields."""
        mock_user = MagicMock()
        mock_user.id = 1
        mock_user.email = "test@example.com"
        mock_user.first_name = "John"
        mock_user.last_name = "Doe"
        mock_user.is_active = True
        mock_user.max_session = 5
        mock_user.created_at = datetime.utcnow()
        mock_user.sessions = []
        mock_user.password_hash = "hashed_password"
        mock_user.to_dict.return_value = {
            "id": 1,
            "email": "test@example.com",
            "first_name": "Jane",
            "last_name": "Doe",
            "is_active": True,
            "max_session": 5,
            "created_at": mock_user.created_at,
        }
        return mock_user

    def _create_mock_tokens(self) -> TokenData:
        """Create mock TokenData object."""
        return TokenData(
            access_token="access_token_123",
            refresh_token="refresh_token_123",
            token_type="bearer",
            expires_in=3600,
        )

    @pytest.mark.asyncio
    async def test_register_success(self, service: UserService) -> None:
        """Test user registration success."""
        user_data = UserRegister(
            email="test@example.com",
            first_name="John",
            middle_name="J",
            last_name="Doe",
            password="SecurePass123!",
            confirm_password="SecurePass123!",
        )
        mock_user = self._create_mock_user()
        mock_tokens = self._create_mock_tokens()

        service.user_repository.get_by_email = AsyncMock(return_value=None)
        service.user_repository.create = AsyncMock(return_value=mock_user)
        service._generate_tokens = MagicMock(return_value=mock_tokens)
        service.user_repository.update = AsyncMock()

        result: AuthResponse = await service.register(user_data)

        assert isinstance(result, AuthResponse)
        assert result.user.email == "test@example.com"
        assert result.tokens.access_token == "access_token_123"
        service.user_repository.get_by_email.assert_called_once_with("test@example.com")
        service.user_repository.create.assert_called_once()

    @pytest.mark.asyncio
    async def test_login_success(self, service: UserService) -> None:
        """Test user login success."""
        credentials = UserLogin(email="test@example.com", password="SecurePass123!")
        mock_user = self._create_mock_user()
        mock_tokens = self._create_mock_tokens()

        service.user_repository.get_by_email = AsyncMock(return_value=mock_user)
        service._check_password = MagicMock(return_value=True)
        service._generate_tokens = MagicMock(return_value=mock_tokens)
        service.user_repository.update = AsyncMock()

        result: AuthResponse = await service.login(credentials)

        assert isinstance(result, AuthResponse)
        assert result.user.email == "test@example.com"
        assert result.tokens.access_token == "access_token_123"
        service.user_repository.get_by_email.assert_called_once_with("test@example.com")
        service._check_password.assert_called_once_with(
            "SecurePass123!", "hashed_password"
        )

    @pytest.mark.asyncio
    async def test_logout_success(self, service: UserService) -> None:
        """Test user logout success."""
        user_id = 1
        access_token = "test_token"
        mock_user = MagicMock()
        mock_user.sessions = ["test_token", "other_token"]
        service.user_repository.get_by_id = AsyncMock(return_value=mock_user)
        service.user_repository.update = AsyncMock()

        await service.logout(user_id, access_token)

        service.user_repository.get_by_id.assert_called_once_with(user_id)
        service.user_repository.update.assert_called_once_with(
            user_id, {"sessions": ["other_token"]}
        )

    @pytest.mark.asyncio
    async def test_get_user_success(self, service: UserService) -> None:
        """Test get user success."""
        user_id = 1
        mock_user = self._create_mock_user()
        service.user_repository.get_by_id = AsyncMock(return_value=mock_user)

        result: UserResponse = await service.get_user(user_id)

        assert isinstance(result, UserResponse)
        assert result.email == "test@example.com"
        service.user_repository.get_by_id.assert_called_once_with(user_id)

    @pytest.mark.asyncio
    async def test_update_user_success(self, service: UserService) -> None:
        """Test update user success."""
        user_id = 1
        update_data = UserUpdate(first_name="Jane")
        mock_user = self._create_mock_user()
        mock_user.email = "test@example.com"

        service.user_repository.get_by_id = AsyncMock(return_value=mock_user)
        service.user_repository.get_by_email = AsyncMock(return_value=None)
        service.user_repository.update = AsyncMock(return_value=mock_user)

        result: UserResponse = await service.update_user(user_id, update_data)

        assert isinstance(result, UserResponse)
        assert result.first_name == "Jane"
        service.user_repository.update.assert_called_once_with(
            user_id, update_data.model_dump(exclude_unset=True)
        )

    @pytest.mark.asyncio
    async def test_change_password_success(self, service: UserService) -> None:
        """Test change password success."""
        user_id = 1
        password_data = ChangePassword(
            current_password="OldPass123!",
            new_password="NewPass123!",
            confirm_new_password="NewPass123!",
        )
        mock_user = MagicMock()
        mock_user.password_hash = "hashed_old_pass"
        service.user_repository.get_by_id = AsyncMock(return_value=mock_user)
        service._check_password = MagicMock(return_value=True)
        service._hash_password = MagicMock(return_value="hashed_new_pass")
        service.user_repository.update_password = AsyncMock()

        result = await service.change_password(user_id, password_data)

        assert result.message == "Password updated successfully"
        service._check_password.assert_called_once_with(
            "OldPass123!", "hashed_old_pass"
        )
        service.user_repository.update_password.assert_called_once_with(
            user_id, "hashed_new_pass"
        )
