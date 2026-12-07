import pytest


@pytest.mark.asyncio
async def test_assistant_help(auth_client):
    r = await auth_client.post(
        "/api/v1/assistant/query", json={"message": ""}
    )
    assert r.status_code == 200
    data = r.json()
    assert data["intent"] == "help"
    assert "Asistente FinSight" in data["answer"]


@pytest.mark.asyncio
async def test_assistant_dashboard_intent(auth_client):
    r = await auth_client.post(
        "/api/v1/assistant/query", json={"message": "como va mi empresa?"}
    )
    assert r.status_code == 200
    assert r.json()["intent"] == "dashboard"


@pytest.mark.asyncio
async def test_assistant_kpis_intent(auth_client):
    r = await auth_client.post(
        "/api/v1/assistant/query", json={"message": "cuales son mis ingresos?"}
    )
    assert r.status_code == 200
    assert r.json()["intent"] == "kpis"


@pytest.mark.asyncio
async def test_assistant_expenses_intent(auth_client):
    r = await auth_client.post(
        "/api/v1/assistant/query", json={"message": "donde gasto mas?"}
    )
    assert r.status_code == 200
    assert r.json()["intent"] == "expenses_by_category"


@pytest.mark.asyncio
async def test_assistant_risk_intent(auth_client):
    r = await auth_client.post(
        "/api/v1/assistant/query", json={"message": "cual es mi nivel de riesgo?"}
    )
    assert r.status_code == 200
    assert r.json()["intent"] == "risk"


@pytest.mark.asyncio
async def test_assistant_unknown_intent(auth_client):
    r = await auth_client.post(
        "/api/v1/assistant/query", json={"message": "hola que tal"}
    )
    assert r.status_code == 200
    assert r.json()["intent"] == "unknown"


@pytest.mark.asyncio
async def test_assistant_unauthenticated(client):
    r = await client.post(
        "/api/v1/assistant/query", json={"message": "hola"}
    )
    assert r.status_code == 401
