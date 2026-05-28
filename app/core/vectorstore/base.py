from abc import ABC, abstractmethod

from langchain_core.documents import Document


class BaseVectorStore(ABC):
    """向量数据库抽象基类"""

    @abstractmethod
    async def add_documents(self, documents: list[Document]) -> list[str]:
        """添加文档到向量存储，返回 ID 列表"""
        ...

    @abstractmethod
    async def similarity_search(
        self, query: str, k: int = 5, filter: dict | None = None
    ) -> list[Document]:
        """相似度搜索"""
        ...

    @abstractmethod
    async def delete_by_document_id(self, document_id: str) -> int:
        """按文档 ID 删除所有分块，返回删除数量"""
        ...

    @abstractmethod
    async def list_documents(self) -> list[dict]:
        """列出所有文档（按 document_id 聚合）"""
        ...
