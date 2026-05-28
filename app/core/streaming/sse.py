"""SSE 事件格式化工具"""

import json
from typing import AsyncIterator

from langchain_core.documents import Document


def token_event(content: str) -> dict:
    return {"type": "token", "content": content}


def sources_event(documents: list[Document]) -> dict:
    return {
        "type": "sources",
        "documents": [
            {
                "source": d.metadata.get("source", "未知"),
                "page": d.metadata.get("page"),
                "content": d.page_content[:200],
                "score": d.metadata.get("score", 0),
            }
            for d in documents
        ],
    }


def done_event(usage: dict | None = None) -> dict:
    result: dict = {"type": "done"}
    if usage:
        result["usage"] = usage
    return result


def error_event(message: str, code: str = "internal_error") -> dict:
    return {"type": "error", "message": message, "code": code}


async def sse_wrap(events: AsyncIterator[dict]) -> AsyncIterator[str]:
    """将事件字典包装为 SSE 格式字符串"""
    async for event in events:
        event_type = event.get("type", "message")
        data = json.dumps(event, ensure_ascii=False)
        yield f"event: {event_type}\ndata: {data}\n\n"
