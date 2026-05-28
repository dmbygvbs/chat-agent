import json
from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.database import get_db
from app.schemas.chat import (
    ChatRequest, ConversationCreate, ConversationOut,
    ConversationDetail, MessageOut,
)
from app.services import conversation_service as conv_svc
from app.services.llm.factory import get_llm_adapter
from app.services.rag.retriever import retrieve_context, build_rag_prompt

router = APIRouter()


@router.post("/conversations", response_model=ConversationOut)
async def create_conversation(
    body: ConversationCreate,
    db: AsyncSession = Depends(get_db),
):
    conv = await conv_svc.create_conversation(db, title=body.title, model_id=body.model_id)
    return ConversationOut(
        id=conv.id, title=conv.title, model_id=conv.model_id,
        created_at=conv.created_at, updated_at=conv.updated_at, message_count=0,
    )


@router.get("/conversations", response_model=list[ConversationOut])
async def list_conversations(db: AsyncSession = Depends(get_db)):
    convs = await conv_svc.list_conversations(db)
    result = []
    for c in convs:
        count = await conv_svc.get_conversation_message_count(db, c.id)
        result.append(ConversationOut(
            id=c.id, title=c.title, model_id=c.model_id,
            created_at=c.created_at, updated_at=c.updated_at,
            message_count=count,
        ))
    return result


@router.get("/conversations/{conv_id}", response_model=ConversationDetail)
async def get_conversation(conv_id: str, db: AsyncSession = Depends(get_db)):
    conv = await conv_svc.get_conversation(db, conv_id)
    if not conv:
        return {"error": "对话不存在"}
    return ConversationDetail(
        id=conv.id, title=conv.title, model_id=conv.model_id,
        created_at=conv.created_at, updated_at=conv.updated_at,
        messages=[
            MessageOut(id=m.id, conversation_id=m.conversation_id, role=m.role, content=m.content, created_at=m.created_at)
            for m in conv.messages
        ],
    )


@router.delete("/conversations/{conv_id}")
async def delete_conversation(conv_id: str, db: AsyncSession = Depends(get_db)):
    ok = await conv_svc.delete_conversation(db, conv_id)
    return {"success": ok}


@router.post("/chat")
async def chat(request: ChatRequest, db: AsyncSession = Depends(get_db)):
    try:
        conv = await conv_svc.get_conversation(db, request.conversation_id)
        if not conv:
            return {"error": "对话不存在"}

        await conv_svc.add_message(db, conv.id, "user", request.message)

        history = await conv_svc.get_messages(db, conv.id)
        messages = [{"role": m.role, "content": m.content} for m in history]

        context = retrieve_context(request.message)
        rag_used = bool(context)
        messages.insert(0, {"role": "system", "content": "你是智能个人助理，可以基于知识库资料和自身知识回答用户问题。当知识库有相关资料时优先参考，同时可以结合你的知识进行补充。如果知识库资料不足以回答问题，请结合自身知识给出最佳回答，并说明哪些信息来自知识库。"})
        if context:
            messages[-1]["content"] = build_rag_prompt(request.message, context)

        adapter = get_llm_adapter(request.model_id)
        reply = await adapter.chat(messages)

        if rag_used and "【参考了知识库文档】" not in reply:
            reply += "\n\n📚 参考了知识库文档"

        msg = await conv_svc.add_message(db, conv.id, "assistant", reply)

        if len(history) <= 2:
            title = request.message[:20] + ("..." if len(request.message) > 20 else "")
            await conv_svc.update_conversation_title(db, conv.id, title)

        return {
            "id": msg.id, "conversation_id": msg.conversation_id,
            "role": msg.role, "content": reply, "created_at": str(msg.created_at),
            "rag_used": rag_used,
        }
    except Exception as e:
        return {"error": f"{type(e).__name__}: {str(e)[:300]}"}


@router.websocket("/ws/chat/{conv_id}")
async def websocket_chat(websocket: WebSocket, conv_id: str):
    await websocket.accept()

    from app.models.database import async_session

    try:
        while True:
            data = await websocket.receive_json()
            message = data.get("message", "")
            model_id = data.get("model_id", "deepseek-chat")

            async with async_session() as db:
                conv = await conv_svc.get_conversation(db, conv_id)
                if not conv:
                    await websocket.send_json({"type": "error", "content": "对话不存在"})
                    continue

                await conv_svc.add_message(db, conv.id, "user", message)
                history = await conv_svc.get_messages(db, conv.id)
                messages = [{"role": m.role, "content": m.content} for m in history]

                context = retrieve_context(message)
                rag_used = bool(context)
                messages.insert(0, {"role": "system", "content": "你是智能个人助理，可以基于知识库资料和自身知识回答用户问题。当知识库有相关资料时优先参考，同时可以结合你的知识进行补充。如果知识库资料不足以回答问题，请结合自身知识给出最佳回答，并说明哪些信息来自知识库。"})
                if context:
                    messages[-1]["content"] = build_rag_prompt(message, context)

                try:
                    adapter = get_llm_adapter(model_id)

                    full_reply = ""
                    async for token in adapter.chat_stream(messages):
                        full_reply += token
                        await websocket.send_json({"type": "token", "content": token})

                    await conv_svc.add_message(db, conv.id, "assistant", full_reply)
                    await websocket.send_json({"type": "done", "rag_used": rag_used})

                    if len(history) <= 2:
                        title = message[:20] + ("..." if len(message) > 20 else "")
                        await conv_svc.update_conversation_title(db, conv.id, title)

                except Exception as e:
                    err = f"{type(e).__name__}: {str(e)[:300]}"
                    await websocket.send_json({"type": "error", "content": err})

    except WebSocketDisconnect:
        pass
    except Exception as e:
        try:
            await websocket.send_json({"type": "error", "content": str(e)[:300]})
        except Exception:
            pass