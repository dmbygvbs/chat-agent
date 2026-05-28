import logging

from fastapi import APIRouter, Depends

from app.api.chat import router as chat_router
from app.api.deps import get_settings, get_vector_store
from app.api.document import router as document_router
from app.api.session import router as session_router
from app.config import Settings
from app.core.vectorstore.base import BaseVectorStore

logger = logging.getLogger(__name__)

api_router = APIRouter()


@api_router.get(
    "/health",
    summary="健康检查",
    description="检查 API 服务、ChromaDB 和 Redis 的运行状态。",
)
async def health_check(
    settings: Settings = Depends(get_settings),
    vector_store: BaseVectorStore = Depends(get_vector_store),
):
    status = {"status": "healthy", "version": "0.1.0"}

    try:
        await vector_store.list_documents()
        status["chromadb"] = "connected"
    except Exception as e:
        status["chromadb"] = f"error: {e}"
        logger.warning("ChromaDB 健康检查失败: %s", e)

    if settings.redis_url:
        try:
            import redis

            r = redis.from_url(settings.redis_url)
            r.ping()
            status["redis"] = "connected"
        except Exception as e:
            status["redis"] = f"error: {e}"

    return status


api_router.include_router(chat_router, prefix="/chat", tags=["对话"])
api_router.include_router(document_router, prefix="/documents", tags=["文档管理"])
api_router.include_router(session_router, prefix="/sessions", tags=["会话管理"])
