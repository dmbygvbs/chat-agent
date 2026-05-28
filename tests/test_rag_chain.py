import pytest
from langchain_core.documents import Document

from app.config import Settings
from app.core.rag.chain import FALLBACK_MESSAGE, RAGChain
from app.core.rag.prompt_strategy import PromptStrategy
from app.core.rag.retriever import RetrievalManager


class TestRAGChain:
    @pytest.fixture
    def settings(self):
        return Settings(
            llm_base_url="https://test.example.com/v1",
            llm_api_key="test-key",
        )

    @pytest.fixture
    async def chain(self, settings, mock_llm_provider, mock_vector_store, mock_memory_manager):
        return RAGChain(
            settings=settings,
            llm_provider=mock_llm_provider,
            retriever=RetrievalManager(settings, mock_vector_store),
            memory_manager=mock_memory_manager,
            prompt_strategy=PromptStrategy(settings),
        )

    @pytest.mark.asyncio
    async def test_empty_retrieval_fallback(self, chain, mock_llm_provider):
        """空检索时返回降级提示，不调用 LLM"""
        events = []
        async for event in chain.stream("session-1", "问题？"):
            events.append(event)

        # 应该有 token(fallback) + done
        types = [e["type"] for e in events]
        assert "token" in types
        assert "done" in types
        assert "error" not in types

        # 不应该调用 LLM
        mock_llm_provider.astream.assert_not_called()

    @pytest.mark.asyncio
    async def test_stream_with_documents(
        self, chain, mock_llm_provider, mock_vector_store
    ):
        """有检索结果时流式调用 LLM"""
        mock_vector_store.similarity_search.return_value = [
            Document(
                page_content="测试文档内容",
                metadata={"source": "test.pdf", "page": 1, "score": 0.9},
            )
        ]
        async def fake_stream(*args, **kwargs):
            yield "回答"
            yield "内容"

        mock_llm_provider.astream.side_effect = fake_stream

        events = []
        async for event in chain.stream("session-1", "问题？"):
            events.append(event)

        types = [e["type"] for e in events]
        assert "token" in types
        assert "sources" in types
        assert "done" in types

        mock_llm_provider.astream.assert_called_once()
