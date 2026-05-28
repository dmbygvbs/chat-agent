from app.config import Settings
from app.core.llm.base import BaseLLMProvider
from app.core.llm.openai_compatible import OpenAICompatibleProvider


def create_llm_provider(settings: Settings) -> BaseLLMProvider:
    """根据配置创建 LLM 提供者实例"""
    return OpenAICompatibleProvider(
        base_url=settings.llm_base_url,
        api_key=settings.llm_api_key,
        model_name=settings.llm_model,
        temperature=settings.llm_temperature,
        max_tokens=settings.llm_max_tokens,
    )
