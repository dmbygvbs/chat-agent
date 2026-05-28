import logging
import shutil
import uuid
from pathlib import Path

from langchain_core.documents import Document

from app.config import Settings
from app.core.document.loader import get_loader
from app.core.document.splitter import create_splitter
from app.core.embedding.base import BaseEmbeddingProvider
from app.core.vectorstore.base import BaseVectorStore

logger = logging.getLogger(__name__)


class DocumentPipeline:
    """文档摄入编排器：加载 → 分块 → 向量化 → 存储"""

    def __init__(
        self,
        settings: Settings,
        embedding_provider: BaseEmbeddingProvider,
        vector_store: BaseVectorStore,
    ):
        self.settings = settings
        self.embedding_provider = embedding_provider
        self.vector_store = vector_store
        self._docs_dir = Path(settings.chroma_persist_dir).parent / "documents"

    @property
    def docs_dir(self) -> Path:
        return self._docs_dir

    async def ingest(self, file_path: Path) -> dict:
        """摄入文档：加载、分块、向量化、存储

        返回: {"document_id": str, "filename": str, "chunk_count": int}
        """
        # 1. 加载文档
        loader = get_loader(file_path)
        raw_docs = loader.load(file_path)
        if not raw_docs:
            logger.warning("文档 %s 无有效内容", file_path.name)
            return {"document_id": "", "filename": file_path.name, "chunk_count": 0}

        # 2. 生成 document_id 并注入元数据
        document_id = uuid.uuid4().hex
        for doc in raw_docs:
            doc.metadata["document_id"] = document_id

        # 3. 语义分块
        splitter = create_splitter(self.settings)
        chunks = splitter.split_documents(raw_docs)
        # 确保每个 chunk 都有 document_id
        for i, chunk in enumerate(chunks):
            chunk.metadata["document_id"] = document_id
            chunk.metadata["chunk_index"] = i

        # 4. 存入向量数据库
        await self.vector_store.add_documents(chunks)

        # 5. 保留原始文件
        self.docs_dir.mkdir(parents=True, exist_ok=True)
        dest = self.docs_dir / f"{document_id}_{file_path.name}"
        shutil.copy2(file_path, dest)

        logger.info(
            "文档 %s 摄入完成: %d 页 → %d 块 (id=%s)",
            file_path.name, len(raw_docs), len(chunks), document_id,
        )
        return {
            "document_id": document_id,
            "filename": file_path.name,
            "chunk_count": len(chunks),
        }

    async def delete(self, document_id: str) -> int:
        """删除文档及其所有分块"""
        deleted = await self.vector_store.delete_by_document_id(document_id)
        # 清理原始文件
        for f in self.docs_dir.glob(f"{document_id}_*"):
            f.unlink(missing_ok=True)
        logger.info("文档 %s 已删除: %d 个分块", document_id, deleted)
        return deleted
