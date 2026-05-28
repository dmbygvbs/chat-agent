import logging
from datetime import datetime, timezone

import chromadb
from chromadb.config import Settings as ChromaSettings
from langchain_chroma import Chroma
from langchain_core.documents import Document

from app.config import Settings
from app.core.embedding.base import BaseEmbeddingProvider
from app.core.vectorstore.base import BaseVectorStore

logger = logging.getLogger(__name__)


class ChromaVectorStore(BaseVectorStore):
    """ChromaDB 向量存储实现"""

    def __init__(self, settings: Settings, embedding_provider: BaseEmbeddingProvider):
        self._settings = settings
        self._client = chromadb.PersistentClient(
            path=settings.chroma_persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self._embedding_fn = embedding_provider.get_embeddings()
        self._collection_name = settings.chroma_collection_name
        self._similarity_threshold = settings.similarity_threshold
        self._store = Chroma(
            client=self._client,
            collection_name=self._collection_name,
            embedding_function=self._embedding_fn,
            collection_metadata={"hnsw:space": "cosine"},
        )
        logger.info(
            "ChromaDB 已连接: %s/%s", settings.chroma_persist_dir, self._collection_name
        )

    async def add_documents(self, documents: list[Document]) -> list[str]:
        return self._store.add_documents(documents)

    async def similarity_search(
        self, query: str, k: int = 5, filter: dict | None = None
    ) -> list[Document]:
        where_filter = filter or {}
        results = self._store.similarity_search_with_score(
            query=query,
            k=k,
            filter=where_filter if where_filter else None,
        )
        # 按阈值过滤并附加 score 到 metadata
        filtered: list[Document] = []
        for doc, score in results:
            if score >= self._similarity_threshold:
                doc.metadata["score"] = round(score, 4)
                filtered.append(doc)
        return filtered

    async def delete_by_document_id(self, document_id: str) -> int:
        collection = self._client.get_collection(self._collection_name)
        result = collection.get(
            where={"document_id": document_id},
            include=[],
        )
        ids_to_delete = result["ids"]
        if ids_to_delete:
            collection.delete(ids=ids_to_delete)
        return len(ids_to_delete)

    async def list_documents(self) -> list[dict]:
        collection = self._client.get_collection(self._collection_name)
        result = collection.get(include=["metadatas"])
        if not result["ids"]:
            return []

        # 按 document_id 聚合
        doc_map: dict[str, dict] = {}
        for i, meta in enumerate(result["metadatas"]):
            if meta is None:
                continue
            doc_id = meta.get("document_id", "unknown")
            if doc_id not in doc_map:
                doc_map[doc_id] = {
                    "document_id": doc_id,
                    "filename": meta.get("source", "unknown"),
                    "chunk_count": 0,
                    "ingested_at": datetime.now(timezone.utc).isoformat(),
                    "status": "ready",
                }
            doc_map[doc_id]["chunk_count"] += 1

        return list(doc_map.values())
