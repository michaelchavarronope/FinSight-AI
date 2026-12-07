import pytest


@pytest.mark.asyncio
async def test_dashboard_summary(auth_client):
    r = await auth_client.get("/api/v1/dashboard/summary")
    assert r.status_code == 200
    data = r.json()
    assert "kpis" in data
    kpis = data["kpis"]
    assert "total_income" in kpis
    assert "total_expense" in kpis
    assert "net_profit" in kpis
    assert "profit_margin" in kpis
    assert "alert_count" in data
    assert "anomaly_count" in data


@pytest.mark.asyncio
async def test_dashboard_unauthenticated(client):
    r = await client.get("/api/v1/dashboard/summary")
    assert r.status_code == 401
