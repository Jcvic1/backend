from unittest.mock import AsyncMock, MagicMock
from typing import Any

import pytest
from fastapi import HTTPException, Request

from src.core.jwt import JWTManager
from src.middleware.auth_middleware import get_current_user, get_token_from_request


class TestAuthMiddleware:
    """Auth middleware tests."""
    
    @pytest.fixture
    def mock_request(self) -> MagicMock:
        """Mock request fixture."""
        return MagicMock(spec=Request)

    @pytest.fixture
    def mock_db(self) -> AsyncMock:
        """Mock database fixture."""
        return AsyncMock()

    @pytest.mark.asyncio
    async def test_get_token_from_request_authorization_header(self, mock_request: MagicMock) -> None:
        """Test token extraction from auth header."""
        mock_request.headers.get.return_value = "Bearer test_token"
        mock_request.cookies.get.return_value = None

        token = await get_token_from_request(mock_request)

        assert token == "test_token"
        mock_request.headers.get.assert_called_once_with("Authorization")

    @pytest.mark.asyncio
    async def test_get_token_from_request_cookie(self, mock_request: MagicMock) -> None:
        """Test token extraction from cookie."""
        mock_request.headers.get.return_value = None
        mock_request.cookies.get.return_value = "cookie_token"

        token = await get_token_from_request(mock_request)

        assert token == "cookie_token"
        mock_request.cookies.get.assert_called_once_with("access_token")

    @pytest.mark.asyncio
    async def test_get_token_from_request_no_token(self, mock_request: MagicMock) -> None:
        """Test no token found."""
        mock_request.headers.get.return_value = None
        mock_request.cookies.get.return_value = None

        token = await get_token_from_request(mock_request)

        assert token is None

    @pytest.mark.asyncio
    async def test_get_current_user_success(self, mock_request: MagicMock, mock_db: AsyncMock) -> None:
        """Test successful current user retrieval."""
        mock_request.headers.get.return_value = "Bearer valid_token"
        mock_jwt_manager = MagicMock(spec=JWTManager)
        mock_jwt_manager.verify_token.return_value = {"id": 1, "email": "test@example.com"}

        mock_user_repo = AsyncMock()
        mock_user = MagicMock()
        mock_user.id = 1
        mock_user.is_active = True
        mock_user.sessions = ["valid_token"]
        mock_user_repo.get_by_id = AsyncMock(return_value=mock_user)

        with pytest.MonkeyPatch().context() as m:
            m.setattr("src.middleware.auth_middleware.jwt_manager", mock_jwt_manager)
            m.setattr("src.middleware.auth_middleware.UserRepository", lambda db: mock_user_repo)

            user = await get_current_user(mock_request, None, mock_db)

        assert user.id == 1
        mock_jwt_manager.verify_token.assert_called_once_with("valid_token")
        mock_user_repo.get_by_id.assert_called_once_with(1)

    @pytest.mark.asyncio
    async def test_get_current_user_invalid_token(self, mock_request: MagicMock, mock_db: AsyncMock) -> None:
        """Test invalid token handling."""
        mock_request.headers.get.return_value = "Bearer invalid_token"
        mock_jwt_manager = MagicMock(spec=JWTManager)
        mock_jwt_manager.verify_token.side_effect = Exception("Invalid token")

        with pytest.MonkeyPatch().context() as m:
            m.setattr("src.middleware.auth_middleware.jwt_manager", mock_jwt_manager)

            with pytest.raises(HTTPException) as exc_info:
                await get_current_user(mock_request, None, mock_db)

            assert exc_info.value.status_code == 401

    @pytest.mark.asyncio
    async def test_get_current_user_inactive_user(self, mock_request: MagicMock, mock_db: AsyncMock) -> None:
        """Test inactive user handling."""
        mock_request.headers.get.return_value = "Bearer valid_token"
        mock_jwt_manager = MagicMock(spec=JWTManager)
        mock_jwt_manager.verify_token.return_value = {"id": 1, "email": "test@example.com"}

        mock_user_repo = AsyncMock()
        mock_user = MagicMock()
        mock_user.id = 1
        mock_user.is_active = False
        mock_user_repo.get_by_id = AsyncMock(return_value=mock_user)

        with pytest.MonkeyPatch().context() as m:
            m.setattr("src.middleware.auth_middleware.jwt_manager", mock_jwt_manager)
            m.setattr("src.middleware.auth_middleware.UserRepository", lambda db: mock_user_repo)

            with pytest.raises(HTTPException) as exc_info:
                await get_current_user(mock_request, None, mock_db)

            assert exc_info.value.status_code == 401

