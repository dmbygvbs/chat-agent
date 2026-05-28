from abc import ABC, abstractmethod

from langchain_core.embeddings import Embeddings


class BaseEmbeddingProvider(ABC):
    """嵌入模型提供者抽象基类"""

    @abstractmethod
    def get_embeddings(self) -> Embeddings:
        """返回 LangChain Embeddings 实例"""
        ...

    async def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """批量嵌入文档"""
        embeddings = self.get_embeddings()
        return await embeddings.aembed_documents(texts)

    async def embed_query(self, text: str) -> list[float]:
        """嵌入单条查询"""
        embeddings = self.get_embeddings()
        return await embeddings.aembed_query(text)
