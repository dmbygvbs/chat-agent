import json
import uuid

from fastapi import APIRouter, File, UploadFile
from sse_starlette.sse import EventSourceResponse

from app.config import settings
from app.prompts import SYSTEM_PROMPT
from app.schemas.chat import ChatRequest
from app.services.file_service import extract_file
from app.services.llm_service import stream_chat

router = APIRouter()

conversations: dict[str, list[dict]] = {}


def _build_user_message(req: ChatRequest) -> dict:
    """构建用户消息，有图片且模型支持视觉时用多模态格式。"""
    file_parts: list[str] = []
    images: list[dict] = []

    if req.files:
        for f in req.files:
            if f.image_base64:
                if settings.vision_enabled:
                    images.append({
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{f.image_mime};base64,{f.image_base64}"
                        },
                    })
                else:
                    file_parts.append(
                        f"【{f.filename}】[图片，当前模型不支持视觉识别]"
                    )
            elif f.text:
                file_parts.append(f"【{f.filename}】\n{f.text}")

    text = req.message
    if file_parts:
        text = req.message + "\n\n" + "\n\n".join(file_parts)

    if images:
        parts: list[dict] = [{"type": "text", "text": text}, *images]
        return {"role": "user", "content": parts}
    else:
        return {"role": "user", "content": text}


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """上传单个文件，提取文本或图片 base64。"""
    content = await file.read()
    result = extract_file(file.filename, content)
    return result.to_dict()


@router.post("/stream")
async def chat_stream(req: ChatRequest):
    conversation_id = req.conversation_id or uuid.uuid4().hex

    if conversation_id not in conversations:
        conversations[conversation_id] = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

    history = conversations[conversation_id]
    user_msg = _build_user_message(req)
    history.append(user_msg)

    async def event_generator():
        full_response = ""
        try:
            async for token in stream_chat(history):
                full_response += token
                yield {"event": "chunk", "data": token}
        except Exception as e:
            error_msg = f"请求失败: {e}"
            full_response = error_msg
            yield {"event": "chunk", "data": error_msg}
        finally:
            history.append({"role": "assistant", "content": full_response})
            yield {
                "event": "done",
                "data": json.dumps({"conversation_id": conversation_id}),
            }

    return EventSourceResponse(event_generator())
