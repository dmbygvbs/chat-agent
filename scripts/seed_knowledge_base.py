"""批量导入测试文档到知识库"""

import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import Settings
from app.core.document.pipeline import DocumentPipeline
from app.core.embedding.factory import create_embedding_provider
from app.core.vectorstore.factory import create_vectorstore

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


async def main(docs_dir: str):
    settings = Settings()
    embedding = create_embedding_provider(settings)
    vector_store = create_vectorstore(settings, embedding)
    pipeline = DocumentPipeline(settings, embedding, vector_store)

    path = Path(docs_dir)
    if not path.is_dir():
        logger.error("目录不存在: %s", docs_dir)
        return

    files = list(path.glob("*"))
    logger.info("发现 %d 个文件待导入", len(files))

    for f in files:
        if f.suffix.lower() not in (".pdf", ".docx", ".doc", ".txt", ".md"):
            continue
        try:
            result = await pipeline.ingest(f)
            logger.info(
                "  ✓ %s → %d 个分块 (id=%s)",
                f.name, result["chunk_count"], result["document_id"],
            )
        except Exception as e:
            logger.error("  ✗ %s 导入失败: %s", f.name, e)

    docs = await vector_store.list_documents()
    logger.info("知识库导入完成，共 %d 个文档", len(docs))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python scripts/seed_knowledge_base.py <文档目录>")
        sys.exit(1)
    asyncio.run(main(sys.argv[1]))
