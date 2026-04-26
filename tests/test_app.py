"""集成测试 - 测试 FastAPI 应用"""
import pytest
from httpx import ASGITransport, AsyncClient
from src.main import app


@pytest.mark.asyncio
async def test_index_page_returns_form():
    """首页应返回搜索表单"""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/")
        assert resp.status_code == 200
        assert "天气预报" in resp.text
        assert "input" in resp.text
        assert 'method="post"' in resp.text


@pytest.mark.asyncio
async def test_empty_city_shows_error():
    """空城市名应显示错误"""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post("/weather", data={"city": ""})
        assert resp.status_code == 200
        assert "请输入城市名称" in resp.text


@pytest.mark.asyncio
async def test_index_has_title():
    """首页应有正确的标题"""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/")
        assert resp.status_code == 200
        assert "<title>天气预报 - 查询天气</title>" in resp.text

@pytest.mark.asyncio
async def test_invalid_city_returns_error_page():
    """无效城市名应显示错误提示（不崩溃）"""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post("/weather", data={"city": "!@#$%"})
        assert resp.status_code == 200
        assert "查询失败" in resp.text or "error" in resp.text.lower()
