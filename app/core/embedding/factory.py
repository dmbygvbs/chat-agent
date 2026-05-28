from app.config import Settings
from app.core.embedding.base import BaseEmbeddingProvider
from app.core.embedding.openai_compatible import OpenAICompatibleEmbeddings


def create_embedding_provider(settings: Settings) -> BaseEmbeddingProvider:
    """根据配置创建嵌入模型提供者实例"""
    return OpenAICompatibleEmbeddings(
        base_url=settings.embedding_base_url,
        api_key=settings.embedding_api_key,
        model=settings.embedding_model,
    )
