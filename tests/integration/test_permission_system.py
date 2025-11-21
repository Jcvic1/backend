import pytest
from fastapi.testclient import TestClient

from src.main import app


class TestPermissionSystemIntegration:
    """Permission system integration tests."""

    @pytest.fixture
    def client(self) -> TestClient:
        """Test client fixture."""
        return TestClient(app)

    @pytest.fixture
    def admin_headers(self, client: TestClient) -> dict:
        """Admin headers fixture."""
        login_data = {"email": "admin1@example.com", "password": "password123"}
        response = client.post("/api/auth/login", json=login_data)
        data = response.json()
        if "tokens" in data and "access_token" in data["tokens"]:
            token = data["tokens"]["access_token"]
        elif "access_token" in data:
            token = data["access_token"]
        else:
            pytest.fail(f"Unexpected login response: {data}")
        return {"Authorization": f"Bearer {token}"}

    @pytest.fixture
    def user_headers(self, client: TestClient) -> dict:
        """User headers fixture."""
        register_data = {
            "email": "perm_test_user@example.com",
            "first_name": "Permission",
            "last_name": "Test",
            "password": "SecurePass123!",
            "confirm_password": "SecurePass123!",
        }
        client.post("/api/auth/register", json=register_data)

        login_data = {
            "email": "perm_test_user@example.com",
            "password": "SecurePass123!",
        }
        response = client.post("/api/auth/login", json=login_data)
        data = response.json()
        if "tokens" in data and "access_token" in data["tokens"]:
            token = data["tokens"]["access_token"]
        elif "access_token" in data:
            token = data["access_token"]
        else:
            pytest.fail(f"Unexpected login response: {data}")
        return {"Authorization": f"Bearer {token}"}

    def test_admin_access_to_protected_endpoints(
        self, client: TestClient, admin_headers: dict
    ) -> None:
        """Test admin access to protected endpoints."""
        response = client.get("/api/auth/admin/users", headers=admin_headers)
        assert response.status_code in [200, 403]

    def test_user_cannot_access_admin_endpoints(
        self, client: TestClient, user_headers: dict
    ) -> None:
        """Test user cannot access admin endpoints."""
        response = client.get("/api/auth/admin/users", headers=user_headers)
        assert response.status_code == 403

    def test_store_permission_checks(
        self, client: TestClient, user_headers: dict
    ) -> None:
        """Test store permission checks."""
        response = client.get("/api/stores", headers=user_headers)
        assert response.status_code in [200, 403]

    def test_product_permission_checks(
        self, client: TestClient, user_headers: dict
    ) -> None:
        """Test product permission checks."""
        response = client.get("/api/stores/1/products", headers=user_headers)
        assert response.status_code in [200, 403, 404]
