from langchain_core.language_models import BaseChatModel
from langchain_openai import ChatOpenAI

from app.core.llm.base import BaseLLMProvider


class OpenAICompatibleProvider(BaseLLMProvider):
    """兼容 OpenAI 协议的 LLM 提供者

    支持 DeepSeek、阿里百炼、本地 Ollama/vLLM 等所有兼容 OpenAI API 的服务。
    """

    def __init__(
        self,
        base_url: str,
        api_key: str,
        model_name: str,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ):
        self._model = ChatOpenAI(
            base_url=base_url,
            api_key=api_key,
            model=model_name,
            temperature=temperature,
            max_tokens=max_tokens,
            streaming=True,
        )

    def get_model(self) -> BaseChatModel:
        return self._model
