import os
import tempfile
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest
from httpx import ASGITransport, AsyncClient


@pytest.fixture
def test_settings_dict():
    """测试用配置字典"""
    return {
        "llm_base_url": "https://test-api.example.com/v1",
        "llm_api_key": "test-key",
        "llm_model": "test-model",
        "llm_temperature": 0.0,
        "llm_max_tokens": 512,
        "embedding_base_url": "https://test-api.example.com/v1",
        "embedding_api_key": "test-key",
        "embedding_model": "test-embedding-model",
        "chunk_size": 500,
        "chunk_overlap": 50,
        "top_k": 3,
        "similarity_threshold": 0.3,
        "max_history_messages": 10,
        "memory_token_budget": 1000,
        "memory_ttl_seconds": 600,
        "intent_similarity_threshold": 0.4,
        "debug": True,
        "log_level": "DEBUG",
    }


@pytest.fixture
def mock_llm_provider():
    """模拟 LLM 提供者"""
    provider = MagicMock()
    provider.get_model.return_value = MagicMock()
    provider.astream = AsyncMock()
    return provider


@pytest.fixture
def mock_embedding_provider():
    """模拟嵌入模型提供者"""
    provider = MagicMock()
    provider.embed_query = AsyncMock(return_value=[0.1] * 1536)
    provider.embed_documents = AsyncMock(return_value=[[0.1] * 1536])
    return provider


@pytest.fixture
def mock_vector_store():
    """模拟向量存储"""
    store = MagicMock()
    store.add_documents = AsyncMock(return_value=["id1", "id2"])
    store.similarity_search = AsyncMock(return_value=[])
    store.delete_by_document_id = AsyncMock(return_value=3)
    store.list_documents = AsyncMock(return_value=[])
    return store


@pytest.fixture
def mock_memory_manager():
    """模拟记忆管理器"""
    mgr = MagicMock()
    mgr.load = AsyncMock(return_value=[])
    mgr.save = AsyncMock(return_value=None)
    mgr.delete_session = AsyncMock(return_value=None)
    mgr.list_sessions = AsyncMock(return_value=[])
    mgr.intent_detector = MagicMock()
    mgr.intent_detector.should_reset = AsyncMock(return_value=False)
    mgr.trim_to_summary = AsyncMock(return_value=[])
    return mgr


@pytest.fixture
async def async_client():
    """FastAPI 测试客户端"""
    from app.main import app

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.fixture
def temp_chroma_dir():
    """临时 ChromaDB 目录"""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


@pytest.fixture
def sample_pdf_bytes():
    """生成最小 PDF 用于测试"""
    # 最小有效 PDF
    return (
        b"%PDF-1.4\n"
        b"1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
        b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
        b"3 0 obj<</Type/Page/MediaBox[0 0 612 792]/Parent 2 0 R/Resources<<>>>>endobj\n"
        b"xref\n0 4\n0000000000 65535 f \n0000000009 00000 n \n0000000058 00000 n \n0000000115 00000 n \n"
        b"trailer<</Size 4/Root 1 0 R>>\n"
        b"startxref\n190\n%%EOF"
    )
