"""Users API tests."""
import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def auth_client(client_with_seed: TestClient):
    """Client with DB, seed, and auth token."""
    r = client_with_seed.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "admin123"},
    )
    assert r.status_code == 200
    token = r.json()["data"]["access_token"]
    client_with_seed.headers = {"Authorization": f"Bearer {token}"}
    return client_with_seed


def test_me(auth_client: TestClient):
    """GET /auth/me returns current user."""
    r = auth_client.get("/api/v1/auth/me")
    assert r.status_code == 200
    data = r.json()
    assert data.get("success") is True
    assert data["data"]["email"] == "admin@example.com"


def test_list_users(auth_client: TestClient):
    """GET /users returns list."""
    r = auth_client.get("/api/v1/users")
    assert r.status_code == 200
    data = r.json()
    assert data.get("success") is True
    assert "data" in data
    assert isinstance(data["data"], list)
