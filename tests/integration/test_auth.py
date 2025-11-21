from fastapi.testclient import TestClient

from src.main import app

client = TestClient(app)


class TestAuthIntegration:
    """Authentication integration tests."""

    def test_register_and_login(self) -> None:
        """Test register and login."""
        register_data = {
            "email": "test@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "password": "SecurePass123!",
            "confirm_password": "SecurePass123!",
        }
        response = client.post("/api/auth/register", json=register_data)
        assert response.status_code == 201

        login_data = {"email": "test@example.com", "password": "SecurePass123!"}
        response = client.post("/api/auth/login", json=login_data)
        assert response.status_code == 200
        assert "tokens" in response.json()
        assert "access_token" in response.json()["tokens"]
