from langchain_core.embeddings import Embeddings
from langchain_openai import OpenAIEmbeddings

from app.core.embedding.base import BaseEmbeddingProvider


class OpenAICompatibleEmbeddings(BaseEmbeddingProvider):
    """兼容 OpenAI 协议的嵌入模型提供者"""

    def __init__(
        self,
        base_url: str,
        api_key: str,
        model: str,
    ):
        self._embeddings = OpenAIEmbeddings(
            base_url=base_url,
            api_key=api_key,
            model=model,
        )

    def get_embeddings(self) -> Embeddings:
        return self._embeddings
