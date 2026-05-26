import pytest
from httpx import AsyncClient
from app.main import app


@pytest.mark.asyncio
async def test_health():
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_search_requires_body():
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post("/api/v1/search", json={})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_suggestions_empty_when_short():
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/api/v1/search/suggestions?q=a")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
