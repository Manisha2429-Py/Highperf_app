# tests/test_app.py
import pytest # type: ignore
from httpx import AsyncClient # type: ignore
from app import app

@pytest.mark.asyncio
async def test_create_and_similarity(tmp_path):
    async with AsyncClient(app=app, base_url="http://test") as ac:
        r1 = await ac.post("/items", json={"name": "A", "vector": "1,0,0"})
        assert r1.status_code == 200
        id1 = r1.json()["id"]

        r2 = await ac.post("/items", json={"name": "B", "vector": "0,1,0"})
        assert r2.status_code == 200
        id2 = r2.json()["id"]

        rs = await ac.get(f"/similarity/{id1}/{id2}")
        assert rs.status_code == 200
        assert "similarity" in rs.json()
