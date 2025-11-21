import pytest
from fastapi.testclient import TestClient

from src.main import app


class TestAuthIntegrationFlow:
    """Authentication integration flow tests."""

    @pytest.fixture
    def client(self) -> TestClient:
        """Test client fixture."""
        return TestClient(app)

    def test_register_login_flow(self, client: TestClient) -> None:
        """Test register and login flow."""
        register_data = {
            "email": "integration_test@example.com",
            "first_name": "Integration",
            "last_name": "Test",
            "password": "SecurePass123!",
            "confirm_password": "SecurePass123!",
        }

        response = client.post("/api/auth/register", json=register_data)
        assert response.status_code == 201
        assert "user" in response.json()
        assert "tokens" in response.json()

        login_data = {
            "email": "integration_test@example.com",
            "password": "SecurePass123!",
        }

        response = client.post("/api/auth/login", json=login_data)
        assert response.status_code == 200
        assert "tokens" in response.json()
        assert "access_token" in response.json()["tokens"]

        access_token = response.json()["tokens"]["access_token"]

        headers = {"Authorization": f"Bearer {access_token}"}
        response = client.get("/api/auth/user", headers=headers)
        assert response.status_code == 200
        assert response.json()["email"] == "integration_test@example.com"

    def test_register_duplicate_email(self, client: TestClient) -> None:
        """Test duplicate email registration."""
        register_data = {
            "email": "duplicate@example.com",
            "first_name": "First",
            "last_name": "User",
            "password": "SecurePass123!",
            "confirm_password": "SecurePass123!",
        }
        client.post("/api/auth/register", json=register_data)

        response = client.post("/api/auth/register", json=register_data)
        assert response.status_code == 422

    def test_login_invalid_credentials(self, client: TestClient) -> None:
        """Test login with invalid credentials."""
        login_data = {
            "email": "nonexistent@example.com",
            "password": "WrongPassword123!",
        }

        response = client.post("/api/auth/login", json=login_data)
        assert response.status_code == 422

    def test_access_protected_endpoint_without_token(self, client: TestClient) -> None:
        """Test protected endpoint without token."""
        response = client.get("/api/auth/user")
        assert response.status_code == 401

    def test_access_protected_endpoint_with_invalid_token(
        self, client: TestClient
    ) -> None:
        """Test protected endpoint with invalid token."""
        headers = {"Authorization": "Bearer invalid_token"}
        response = client.get("/api/auth/user", headers=headers)
        assert response.status_code == 401
