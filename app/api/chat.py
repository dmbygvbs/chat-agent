import json
import logging

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse

from app.api.deps import get_rag_chain
from app.api.schemas.chat import ChatRequest, ChatResponse, SourceDocument
from app.core.rag.chain import RAGChain

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/stream",
    summary="SSE 流式对话",
    description="发送消息并接收流式回答（Server-Sent Events）。事件类型包括 token（逐字推送）、sources（引用来源）、done（完成）。",
)
async def chat_stream(
    request: ChatRequest,
    rag_chain: RAGChain = Depends(get_rag_chain),
):
    async def generate():
        async for event in rag_chain.stream(
            session_id=request.session_id,
            question=request.message,
        ):
            data = json.dumps(event, ensure_ascii=False)
            yield f"event: {event.get('type', 'message')}\ndata: {data}\n\n"

    return StreamingResponse(
        content=generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.post(
    "",
    response_model=ChatResponse,
    summary="同步对话",
    description="发送消息并一次性返回完整回答，包含引用来源和 Token 用量。",
)
async def chat(
    request: ChatRequest,
    rag_chain: RAGChain = Depends(get_rag_chain),
):
    answer_parts: list[str] = []
    sources: list[SourceDocument] = []

    async for event in rag_chain.stream(
        session_id=request.session_id,
        question=request.message,
    ):
        if event["type"] == "token":
            answer_parts.append(event["content"])
        elif event["type"] == "sources":
            sources = [
                SourceDocument(
                    source=d["source"],
                    page=d.get("page"),
                    content=d["content"],
                    score=d.get("score", 0),
                )
                for d in (event.get("documents") or [])
            ]
        elif event["type"] == "error":
            raise HTTPException(
                status_code=500, detail=event.get("message", "服务内部错误")
            )

    return ChatResponse(
        session_id=request.session_id,
        answer="".join(answer_parts),
        sources=sources,
    )
