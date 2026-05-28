from abc import ABC, abstractmethod
from typing import AsyncIterator

from langchain_core.language_models import BaseChatModel


class BaseLLMProvider(ABC):
    """LLM 提供者抽象基类"""

    @abstractmethod
    def get_model(self) -> BaseChatModel:
        """返回 LangChain BaseChatModel 实例"""
        ...

    async def ainvoke(self, messages: list) -> str:
        """调用模型返回完整响应"""
        model = self.get_model()
        response = await model.ainvoke(messages)
        return response.content  # type: ignore[no-any-return]

    async def astream(self, messages: list) -> AsyncIterator[str]:
        """流式调用模型，逐 token 产出"""
        model = self.get_model()
        async for chunk in model.astream(messages):
            if chunk.content:
                yield chunk.content
