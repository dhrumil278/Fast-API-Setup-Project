"""Auth API tests."""
import pytest
from fastapi.testclient import TestClient


def test_health(client: TestClient):
    """Health check returns 200."""
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    data = r.json()
    assert data.get("success") is True
    assert data.get("data", {}).get("status") == "ok"


def test_login_success(client_with_seed: TestClient):
    """Login with default admin returns token."""
    r = client_with_seed.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "admin123"},
    )
    assert r.status_code == 200
    data = r.json()
    assert data.get("success") is True
    assert "access_token" in data.get("data", {})


def test_login_invalid(client_with_seed: TestClient):
    """Login with wrong password returns 401."""
    r = client_with_seed.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "wrong"},
    )
    assert r.status_code == 401


def test_register_and_login(client_with_seed: TestClient):
    """Register then login works."""
    r = client_with_seed.post(
        "/api/v1/auth/register",
        json={
            "email": "user@example.com",
            "full_name": "Test User",
            "password": "secret123",
        },
    )
    assert r.status_code == 201
    r2 = client_with_seed.post(
        "/api/v1/auth/login",
        json={"email": "user@example.com", "password": "secret123"},
    )
    assert r2.status_code == 200
    assert "access_token" in r2.json().get("data", {})
