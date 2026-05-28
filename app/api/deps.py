from functools import lru_cache

from app.config import Settings
from app.core.embedding.base import BaseEmbeddingProvider
from app.core.embedding.factory import create_embedding_provider
from app.core.llm.base import BaseLLMProvider
from app.core.llm.factory import create_llm_provider
from app.core.memory.manager import MemoryManager
from app.core.rag.chain import RAGChain
from app.core.rag.prompt_strategy import PromptStrategy
from app.core.rag.retriever import RetrievalManager
from app.core.vectorstore.base import BaseVectorStore
from app.core.vectorstore.factory import create_vectorstore
from app.core.document.pipeline import DocumentPipeline


@lru_cache
def get_settings() -> Settings:
    return Settings()


# ── 核心组件单例 ──────────────────────

_llm_provider: BaseLLMProvider | None = None
_embedding_provider: BaseEmbeddingProvider | None = None
_vector_store: BaseVectorStore | None = None
_memory_manager: MemoryManager | None = None
_rag_chain: RAGChain | None = None
_document_pipeline: DocumentPipeline | None = None


def get_llm_provider() -> BaseLLMProvider:
    global _llm_provider
    if _llm_provider is None:
        _llm_provider = create_llm_provider(get_settings())
    return _llm_provider


def get_embedding_provider() -> BaseEmbeddingProvider:
    global _embedding_provider
    if _embedding_provider is None:
        _embedding_provider = create_embedding_provider(get_settings())
    return _embedding_provider


def get_vector_store() -> BaseVectorStore:
    global _vector_store
    if _vector_store is None:
        _vector_store = create_vectorstore(get_settings(), get_embedding_provider())
    return _vector_store


def get_memory_manager() -> MemoryManager:
    global _memory_manager
    if _memory_manager is None:
        _memory_manager = MemoryManager(get_settings())
        _memory_manager.intent_detector.set_embedding_provider(get_embedding_provider())
    return _memory_manager


def get_rag_chain() -> RAGChain:
    global _rag_chain
    if _rag_chain is None:
        settings = get_settings()
        _rag_chain = RAGChain(
            settings=settings,
            llm_provider=get_llm_provider(),
            retriever=RetrievalManager(settings, get_vector_store()),
            memory_manager=get_memory_manager(),
            prompt_strategy=PromptStrategy(settings),
        )
    return _rag_chain


def get_document_pipeline() -> DocumentPipeline:
    global _document_pipeline
    if _document_pipeline is None:
        _document_pipeline = DocumentPipeline(
            settings=get_settings(),
            embedding_provider=get_embedding_provider(),
            vector_store=get_vector_store(),
        )
    return _document_pipeline
