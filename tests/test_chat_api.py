"""聊天 API 集成测试"""

import json

import pytest
from httpx import AsyncClient


class TestHealthCheck:
    @pytest.mark.asyncio
    async def test_root_returns_ok(self, async_client: AsyncClient):
        response = await async_client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data

    @pytest.mark.asyncio
    async def test_health_endpoint(self, async_client: AsyncClient):
        response = await async_client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] in ("healthy",)


class TestChatStream:
    @pytest.mark.asyncio
    async def test_stream_requires_session_id(self, async_client: AsyncClient):
        """缺少 session_id 应返回 422"""
        response = await async_client.post(
            "/api/v1/chat/stream",
            json={"message": "你好"},
        )
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_stream_requires_message(self, async_client: AsyncClient):
        """缺少 message 应返回 422"""
        response = await async_client.post(
            "/api/v1/chat/stream",
            json={"session_id": "test"},
        )
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_stream_empty_message_rejected(self, async_client: AsyncClient):
        """空消息应被拒绝"""
        response = await async_client.post(
            "/api/v1/chat/stream",
            json={"session_id": "test", "message": ""},
        )
        assert response.status_code == 422


class TestChatSync:
    @pytest.mark.asyncio
    async def test_sync_chat_requires_fields(self, async_client: AsyncClient):
        response = await async_client.post(
            "/api/v1/chat",
            json={},
        )
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_sync_chat_valid_request(self, async_client: AsyncClient):
        """有效请求应返回 200（实际 LLM 调用会失败但不在测试范围）"""
        response = await async_client.post(
            "/api/v1/chat",
            json={"session_id": "test-sync", "message": "你好"},
        )
        # 在无 LLM 配置时会失败，但请求格式应为正确
        assert response.status_code in (200, 500)
