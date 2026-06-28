import pytest
from httpx import AsyncClient
from graphrag_nexus.api.main import app
import io

@pytest.mark.asyncio
async def test_api_health_check():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/health")
    assert response.status_code == 200
    assert "status" in response.json()

@pytest.mark.asyncio
async def test_ingest_endpoint():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        file_content = b"This is a test document."
        files = {"file": ("test.txt", file_content, "text/plain")}
        
        response = await ac.post("/api/v1/ingest", files=files)
        
    assert response.status_code == 200
    data = response.json()
    assert "job_id" in data
    assert data["status"] == "processing"

@pytest.mark.asyncio
async def test_query_endpoint():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post(
            "/api/v1/query",
            json={"text": "What is AI?", "mode": "local"}
        )
        
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
