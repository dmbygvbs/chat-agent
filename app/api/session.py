from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import get_memory_manager
from app.core.memory.manager import MemoryManager

router = APIRouter()


@router.get(
    "",
    summary="会话列表",
    description="列出当前所有活跃的对话会话。",
)
async def list_sessions(
    memory: MemoryManager = Depends(get_memory_manager),
):
    sessions = await memory.list_sessions()
    return {"sessions": sessions, "total": len(sessions)}


@router.delete(
    "/{session_id}",
    summary="删除会话",
    description="删除指定会话的对话历史记录。",
)
async def delete_session(
    session_id: str,
    memory: MemoryManager = Depends(get_memory_manager),
):
    try:
        await memory.delete_session(session_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除会话失败: {e}")

    return {"session_id": session_id, "status": "deleted"}
