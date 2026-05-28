import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.router import api_router
from app.config import Settings
from app.exceptions import AppError
from app.middleware.error_handler import ERROR_STATUS_MAP
from app.middleware.request_id import RequestIDMiddleware
from app.middleware.request_logging import RequestLoggingMiddleware

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

settings = Settings()


@asynccontextmanager
async def lifespan(app: FastAPI):  # pragma: no cover
    logger.info("应用启动中...")
    yield
    logger.info("应用关闭中...")


app = FastAPI(
    title="智能体 - LangChain RAG 智能对话应用",
    description="""
企业级智能对话系统，支持通用知识问答与 AI 客服两大场景。

## 功能特性

- **RAG 检索增强**：基于 LangChain 的文档检索增强生成
- **三层提示策略**：System Prompt + 检索上下文 + 用户输入
- **流式输出**：SSE 实时推送，打字机效果
- **多轮对话**：会话记忆管理，支持意图切换
- **文档管理**：支持 PDF / Word / TXT / Markdown 文档上传与解析

## 快速开始

1. 上传文档 → `POST /api/v1/documents/upload`
2. 开始对话 → `POST /api/v1/chat/stream`
3. 管理会话 → `GET /api/v1/sessions`

## 技术栈

Python · LangChain · FastAPI · ChromaDB · DeepSeek
""",
    version="0.1.0",
    lifespan=lifespan,
    swagger_ui_parameters={
        "displayRequestDuration": True,
        "filter": True,
        "tryItOutEnabled": True,
    },
)

app.state.settings = settings

# 中间件
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(RequestIDMiddleware)


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    status_code = ERROR_STATUS_MAP.get(type(exc), 500)
    return JSONResponse(
        status_code=status_code,
        content={"error": exc.code, "message": exc.message},
    )


app.include_router(api_router, prefix="/api/v1")


@app.get("/", summary="根路径", description="返回服务基本信息")
async def root():
    return {
        "应用": "智能体 API 服务",
        "版本": "0.1.0",
        "文档": "/docs",
        "健康检查": "/api/v1/health",
    }
