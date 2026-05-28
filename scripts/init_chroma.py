"""初始化 ChromaDB 集合并验证连接"""

import logging
import sys
from pathlib import Path

# 添加项目根路径
sys.path.insert(0, str(Path(__file__).parent.parent))

import chromadb
from chromadb.config import Settings as ChromaSettings

from app.config import Settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def main():
    settings = Settings()
    logger.info("ChromaDB 持久化目录: %s", settings.chroma_persist_dir)

    client = chromadb.PersistentClient(
        path=settings.chroma_persist_dir,
        settings=ChromaSettings(anonymized_telemetry=False),
    )

    # 获取或创建集合
    collection = client.get_or_create_collection(
        name=settings.chroma_collection_name,
        metadata={"hnsw:space": "cosine"},
    )

    count = collection.count()
    logger.info("集合 '%s' 就绪，当前文档数: %d", settings.chroma_collection_name, count)
    logger.info("ChromaDB 初始化完成")


if __name__ == "__main__":
    main()
