from app.config import Settings
from app.core.embedding.base import BaseEmbeddingProvider
from app.core.vectorstore.base import BaseVectorStore
from app.core.vectorstore.chroma_store import ChromaVectorStore


def create_vectorstore(
    settings: Settings, embedding_provider: BaseEmbeddingProvider
) -> BaseVectorStore:
    """根据配置创建向量存储实例"""
    return ChromaVectorStore(settings, embedding_provider)
