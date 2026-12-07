import pytest


@pytest.mark.asyncio
async def test_get_me(auth_client):
    r = await auth_client.get("/api/v1/users/me")
    assert r.status_code == 200
    data = r.json()
    assert data["email"] == "admin@techsolutions.com"
    assert "id" in data


@pytest.mark.asyncio
async def test_get_company(auth_client):
    r = await auth_client.get("/api/v1/users/company")
    assert r.status_code == 200
    data = r.json()
    assert data["name"] == "TechSolutions SAS"


@pytest.mark.asyncio
async def test_change_password_wrong_current(auth_client):
    r = await auth_client.post(
        "/api/v1/users/me/change-password",
        json={"current_password": "wrongcurrent", "new_password": "newpass1234"},
    )
    assert r.status_code in (400, 401, 422)
