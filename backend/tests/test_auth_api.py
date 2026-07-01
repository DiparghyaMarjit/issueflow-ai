"""Authentication API integration tests."""

import pytest

pytestmark = pytest.mark.integration


@pytest.mark.asyncio
async def test_register_and_login(client):
    email = "auth-flow@example.com"
    password = "SecurePass123!"

    register = await client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": "Auth User", "password": password},
    )
    assert register.status_code == 201
    body = register.json()
    assert body["email"] == email
    assert "id" in body

    login = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert login.status_code == 200
    tokens = login.json()
    assert "access_token" in tokens
    assert "refresh_token" in tokens


@pytest.mark.asyncio
async def test_login_invalid_credentials(client):
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@example.com", "password": "wrong"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_me_requires_auth(client):
    response = await client.get("/api/v1/auth/me")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_me_returns_user(client, auth_headers):
    response = await client.get("/api/v1/auth/me", headers=auth_headers)
    assert response.status_code == 200
    user = response.json()
    assert user["email"] == "testuser@example.com"
    assert user["full_name"] == "Test User"


@pytest.mark.asyncio
async def test_refresh_token_rotation(client, auth_headers):
    login = await client.post(
        "/api/v1/auth/login",
        json={"email": "testuser@example.com", "password": "SecurePass123!"},
    )
    refresh_token = login.json()["refresh_token"]

    refresh = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert refresh.status_code == 200
    new_tokens = refresh.json()
    assert new_tokens["access_token"]
    assert new_tokens["refresh_token"] != refresh_token


@pytest.mark.asyncio
async def test_logout_revokes_refresh_token(client, auth_headers):
    login = await client.post(
        "/api/v1/auth/login",
        json={"email": "testuser@example.com", "password": "SecurePass123!"},
    )
    refresh_token = login.json()["refresh_token"]

    logout = await client.post(
        "/api/v1/auth/logout",
        json={"refresh_token": refresh_token},
    )
    assert logout.status_code == 200

    refresh = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert refresh.status_code == 401


@pytest.mark.asyncio
async def test_forgot_password_always_returns_success(client):
    response = await client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "unknown@example.com"},
    )
    assert response.status_code == 200
    assert "message" in response.json()
