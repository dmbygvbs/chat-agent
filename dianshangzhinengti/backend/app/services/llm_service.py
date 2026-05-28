from collections.abc import AsyncIterator

from openai import AsyncOpenAI

from app.config import settings

_client = AsyncOpenAI(
    api_key=settings.deepseek_api_key,
    base_url=settings.deepseek_base_url,
)


def _choose_model(messages: list[dict]) -> str:
    """检测消息中是否包含图片，选择合适的模型。"""
    has_image = False
    for msg in messages:
        content = msg.get("content")
        if isinstance(content, list):
            for part in content:
                if isinstance(part, dict) and part.get("type") == "image_url":
                    has_image = True
                    break
    if has_image and settings.vision_enabled:
        return settings.deepseek_vision_model
    return settings.deepseek_model


async def stream_chat(
    messages: list[dict],
) -> AsyncIterator[str]:
    """调用 DeepSeek 流式生成，每次 yield 一个 token 文本。"""
    model = _choose_model(messages)
    response = await _client.chat.completions.create(
        model=model,
        messages=messages,  # type: ignore[arg-type]
        stream=True,
    )
    async for chunk in response:
        delta = chunk.choices[0].delta if chunk.choices else None
        if delta and delta.content:
            yield delta.content
