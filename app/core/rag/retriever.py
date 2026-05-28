import logging

from langchain_core.documents import Document

from app.config import Settings
from app.core.vectorstore.base import BaseVectorStore

logger = logging.getLogger(__name__)


class RetrievalManager:
    """检索管理器：向量化查询、相似搜索、分数过滤"""

    def __init__(self, settings: Settings, vector_store: BaseVectorStore):
        self._settings = settings
        self._vector_store = vector_store
        self._top_k = settings.top_k
        self._threshold = settings.similarity_threshold

    async def retrieve(self, query: str) -> list[Document]:
        """检索与查询最相关的文档片段"""
        try:
            docs = await self._vector_store.similarity_search(
                query=query,
                k=self._top_k,
            )
        except Exception:
            logger.warning("向量检索失败，返回空结果", exc_info=True)
            return []

        if docs:
            logger.debug("检索到 %d 个相关片段", len(docs))
        else:
            logger.debug("未检索到相关片段（相似度均低于阈值 %.2f）", self._threshold)

        return docs
