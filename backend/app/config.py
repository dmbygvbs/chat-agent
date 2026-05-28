import os
from dotenv import load_dotenv

load_dotenv(override=True)


class Settings:
    APP_NAME: str = "ChatAgent"
    APP_VERSION: str = "0.1.0"

    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./chat_agent.db")
    CHROMA_PERSIST_DIR: str = os.getenv("CHROMA_PERSIST_DIR", "./chroma_data")

    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_BASE_URL: str = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    QWEN_API_KEY: str = os.getenv("QWEN_API_KEY", "")
    DEEPSEEK_API_KEY: str = os.getenv("DEEPSEEK_API_KEY", "")
    DEEPSEEK_BASE_URL: str = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")

    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "./uploads")
    MAX_UPLOAD_SIZE_MB: int = int(os.getenv("MAX_UPLOAD_SIZE_MB", "20"))

    SUPPORTED_MODELS: list[dict] = [
        {"id": "gpt-4o", "name": "GPT-4o", "provider": "openai"},
        {"id": "gpt-4o-mini", "name": "GPT-4o Mini", "provider": "openai"},
        {"id": "gpt-4-turbo", "name": "GPT-4 Turbo", "provider": "openai"},
        {"id": "qwen-turbo", "name": "通义千问 Turbo", "provider": "qwen"},
        {"id": "qwen-plus", "name": "通义千问 Plus", "provider": "qwen"},
        {"id": "deepseek-chat", "name": "DeepSeek Chat", "provider": "deepseek"},
        {"id": "deepseek-reasoner", "name": "DeepSeek Reasoner", "provider": "deepseek"},
    ]


settings = Settings()
