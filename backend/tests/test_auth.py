import pytest


@pytest.mark.asyncio
async def test_login_success(client):
    r = await client.post(
        "/api/v1/auth/login",
        data={"username": "admin@techsolutions.com", "password": "demo1234"},
    )
    assert r.status_code == 200
    data = r.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password(client):
    r = await client.post(
        "/api/v1/auth/login",
        data={"username": "admin@techsolutions.com", "password": "wrongpass"},
    )
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_login_nonexistent_user(client):
    r = await client.post(
        "/api/v1/auth/login",
        data={"username": "nobody@test.com", "password": "test1234"},
    )
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_protected_endpoint_no_token(client):
    r = await client.get("/api/v1/users/me")
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_protected_endpoint_invalid_token(client):
    r = await client.get(
        "/api/v1/users/me",
        headers={"Authorization": "Bearer invalidtoken123"},
    )
    assert r.status_code == 401
