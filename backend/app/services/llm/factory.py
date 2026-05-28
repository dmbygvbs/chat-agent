from app.config import settings
from app.services.llm.base import BaseLLMAdapter
from app.services.llm.openai_adapter import OpenAIAdapter


_provider_config = {
    "openai": {
        "api_key": settings.OPENAI_API_KEY,
        "base_url": settings.OPENAI_BASE_URL,
    },
    "qwen": {
        "api_key": settings.QWEN_API_KEY,
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
    },
    "deepseek": {
        "api_key": settings.DEEPSEEK_API_KEY,
        "base_url": settings.DEEPSEEK_BASE_URL,
    },
}


def get_llm_adapter(model_id: str) -> BaseLLMAdapter:
    """根据 model_id 返回对应的适配器实例"""
    models = {m["id"]: m for m in settings.SUPPORTED_MODELS}
    model_info = models.get(model_id)
    if not model_info:
        raise ValueError(f"Unsupported model: {model_id}")

    provider = model_info["provider"]
    config = _provider_config.get(provider)
    if not config:
        raise ValueError(f"Unknown provider: {provider}")

    return OpenAIAdapter(
        model_id=model_id,
        api_key=config["api_key"],
        base_url=config["base_url"],
    )
