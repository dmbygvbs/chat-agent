from typing import AsyncGenerator
from app.services.llm.base import BaseLLMAdapter


class OpenAIAdapter(BaseLLMAdapter):
    """OpenAI 适配器，兼容所有 OpenAI 接口格式的模型"""

    def __init__(self, model_id: str, api_key: str, base_url: str | None = None):
        super().__init__(model_id, api_key, base_url)
        from openai import AsyncOpenAI
        self.client = AsyncOpenAI(
            api_key=api_key,
            base_url=base_url or "https://api.openai.com/v1",
        )

    async def chat_stream(
        self, messages: list[dict], **kwargs
    ) -> AsyncGenerator[str, None]:
        stream = await self.client.chat.completions.create(
            model=self.model_id,
            messages=messages,
            stream=True,
            **kwargs,
        )
        async for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    async def chat(self, messages: list[dict], **kwargs) -> str:
        response = await self.client.chat.completions.create(
            model=self.model_id,
            messages=messages,
            **kwargs,
        )
        return response.choices[0].message.content or ""
