import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.database.session import async_engine
from app.main import app

_cached_token: str | None = None


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c
    await async_engine.dispose()


@pytest_asyncio.fixture
async def auth_client():
    global _cached_token
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        if _cached_token is None:
            r = await c.post(
                "/api/v1/auth/login",
                data={"username": "admin@techsolutions.com", "password": "demo1234"},
            )
            assert r.status_code == 200, f"Login failed: {r.text}"
            _cached_token = r.json()["access_token"]
        c.headers["Authorization"] = f"Bearer {_cached_token}"
        yield c
    await async_engine.dispose()
