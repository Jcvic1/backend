from unittest.mock import AsyncMock, MagicMock

import pytest

from src.core.permission_checker import PermissionChecker


class TestPermissionChecker:
    """Permission checker tests."""
    
    @pytest.fixture
    def mock_db(self) -> AsyncMock:
        """Mock database fixture."""
        return AsyncMock()

    @pytest.fixture
    def checker(self, mock_db: AsyncMock) -> PermissionChecker:
        """Permission checker fixture."""
        return PermissionChecker(mock_db)

    @pytest.mark.asyncio
    async def test_has_global_permission_success(self, checker: PermissionChecker) -> None:
        """Test global permission success."""
        user_id = 1
        permission_code = "user.read"

        mock_user_role = MagicMock()
        mock_user_role.resource_id = None

        mock_permission = MagicMock()
        mock_permission.code = "user.read"

        checker.admin_repo.get_user_roles = AsyncMock(return_value=[mock_user_role])
        checker.role_repo.get_role_permissions = AsyncMock(return_value=[mock_permission])

        result = await checker.has_global_permission(user_id, permission_code)

        assert result is True
        checker.admin_repo.get_user_roles.assert_called_once_with(user_id)

    @pytest.mark.asyncio
    async def test_has_global_permission_no_access(self, checker: PermissionChecker) -> None:
        """Test global permission denied."""
        user_id = 1
        permission_code = "user.read"

        mock_user_role = MagicMock()
        mock_user_role.resource_id = None

        mock_permission = MagicMock()
        mock_permission.code = "product.read"

        checker.admin_repo.get_user_roles = AsyncMock(return_value=[mock_user_role])
        checker.role_repo.get_role_permissions = AsyncMock(return_value=[mock_permission])

        result = await checker.has_global_permission(user_id, permission_code)

        assert result is False

    @pytest.mark.asyncio
    async def test_has_store_permission_success(self, checker: PermissionChecker) -> None:
        """Test store permission success."""
        user_id = 1
        permission_code = "product.edit"
        store_id = 1

        mock_store = MagicMock()
        mock_store.resource_id = 123

        mock_user_role = MagicMock()
        mock_user_role.resource_id = 123

        mock_permission = MagicMock()
        mock_permission.code = "product.edit"

        checker.store_repo.get_by_id = AsyncMock(return_value=mock_store)
        checker.admin_repo.get_user_roles = AsyncMock(return_value=[mock_user_role])
        checker.role_repo.get_role_permissions = AsyncMock(return_value=[mock_permission])

        result = await checker.has_store_permission(user_id, permission_code, store_id)

        assert result is True
        checker.store_repo.get_by_id.assert_called_once_with(store_id)

    @pytest.mark.asyncio
    async def test_has_store_permission_global_access(self, checker: PermissionChecker) -> None:
        """Test store permission with global role."""
        user_id = 1
        permission_code = "product.edit"
        store_id = 1

        mock_store = MagicMock()
        mock_store.resource_id = 123

        mock_user_role = MagicMock()
        mock_user_role.resource_id = None

        mock_permission = MagicMock()
        mock_permission.code = "product.edit"

        checker.store_repo.get_by_id = AsyncMock(return_value=mock_store)
        checker.admin_repo.get_user_roles = AsyncMock(return_value=[mock_user_role])
        checker.role_repo.get_role_permissions = AsyncMock(return_value=[mock_permission])

        result = await checker.has_store_permission(user_id, permission_code, store_id)

        assert result is True

    @pytest.mark.asyncio
    async def test_get_user_store_permissions(self, checker: PermissionChecker) -> None:
        """Test get user store permissions."""
        user_id = 1
        store_id = 1

        mock_store = MagicMock()
        mock_store.resource_id = 123

        mock_user_role = MagicMock()
        mock_user_role.resource_id = 123

        mock_permission = MagicMock()
        mock_permission.code = "product.edit"

        checker.store_repo.get_by_id = AsyncMock(return_value=mock_store)
        checker.admin_repo.get_user_roles = AsyncMock(return_value=[mock_user_role])
        checker.role_repo.get_role_permissions = AsyncMock(return_value=[mock_permission])

        result = await checker.get_user_store_permissions(user_id, store_id)

        assert "product.edit" in result
        checker.store_repo.get_by_id.assert_called_once_with(store_id)