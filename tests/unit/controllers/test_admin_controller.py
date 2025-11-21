from unittest.mock import AsyncMock, MagicMock

import pytest

from src.controllers.auth.admin_controller import AdminController
from src.validators import UserRegister, UserRoleCreate, UserRoleUpdate, UserUpdate


class TestAdminController:
    """Admin controller tests."""

    @pytest.fixture
    def mock_db(self) -> AsyncMock:
        """Mock database session."""
        return AsyncMock()

    @pytest.fixture
    def controller(self, mock_db: AsyncMock) -> AdminController:
        """Admin controller fixture."""
        return AdminController(mock_db)

    @pytest.mark.asyncio
    async def test_admin_get_users_success(self, controller: AdminController) -> None:
        """Test admin get users success."""
        mock_response = MagicMock()
        controller.service.get_users = AsyncMock(return_value=mock_response)

        result = await controller.admin_get_users(page=1, limit=10)

        assert result == mock_response
        controller.service.get_users.assert_called_once_with(1, 10, None, None, None)

    @pytest.mark.asyncio
    async def test_admin_get_user_success(self, controller: AdminController) -> None:
        """Test admin get user success."""
        user_id = 1
        mock_user = MagicMock()
        controller.service.get_user = AsyncMock(return_value=mock_user)

        result = await controller.admin_get_user(user_id)

        assert result == mock_user
        controller.service.get_user.assert_called_once_with(user_id)

    @pytest.mark.asyncio
    async def test_admin_create_user_success(self, controller: AdminController) -> None:
        """Test admin create user success."""
        user_data = UserRegister(
            email="admin@example.com",
            first_name="Admin",
            last_name="User",
            password="AdminPass123!",
            confirm_password="AdminPass123!",
        )
        mock_response = MagicMock()
        controller.service.register = AsyncMock(return_value=mock_response)

        result = await controller.admin_create_user(user_data)

        assert result == mock_response
        controller.service.register.assert_called_once_with(user_data)

    @pytest.mark.asyncio
    async def test_admin_update_user_success(self, controller: AdminController) -> None:
        """Test admin update user success."""
        user_id = 1
        update_data = UserUpdate(first_name="Updated")
        mock_user = MagicMock()
        controller.service.update_user = AsyncMock(return_value=mock_user)

        result = await controller.admin_update_user(user_id, update_data)

        assert result == mock_user
        controller.service.update_user.assert_called_once_with(user_id, update_data)

    @pytest.mark.asyncio
    async def test_admin_assign_role_to_user_success(
        self, controller: AdminController
    ) -> None:
        """Test admin assign role to user success."""
        user_id = 1
        role_data = UserRoleCreate(user_id=1, role_id=1, resource_id=None)
        mock_response = MagicMock()
        controller.service.assign_role_to_user = AsyncMock(return_value=mock_response)

        result = await controller.admin_assign_role_to_user(user_id, role_data)

        assert result == mock_response
        controller.service.assign_role_to_user.assert_called_once_with(
            user_id, role_data
        )

    @pytest.mark.asyncio
    async def test_admin_update_user_role_success(
        self, controller: AdminController
    ) -> None:
        """Test admin update user role success."""
        user_id = 1
        role_id = 1
        role_data = UserRoleUpdate(resource_id=2)
        mock_response = MagicMock()
        controller.service.update_user_role = AsyncMock(return_value=mock_response)

        result = await controller.admin_update_user_role(user_id, role_id, role_data)

        assert result == mock_response
        controller.service.update_user_role.assert_called_once_with(
            user_id, role_id, role_data
        )

    @pytest.mark.asyncio
    async def test_admin_get_stats_success(self, controller: AdminController) -> None:
        """Test admin get stats success."""
        mock_stats = MagicMock()
        controller.service.get_stats = AsyncMock(return_value=mock_stats)

        result = await controller.admin_get_stats()

        assert result == mock_stats
        controller.service.get_stats.assert_called_once()
