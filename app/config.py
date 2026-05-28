from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # ── LLM ────────────────────────────────────
    llm_base_url: str = Field(default="https://api.openai.com/v1")
    llm_api_key: str = Field(default="")
    llm_model: str = Field(default="gpt-3.5-turbo")
    llm_temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    llm_max_tokens: int = Field(default=2048, ge=1, le=32768)

    # ── Embedding ──────────────────────────────
    embedding_base_url: str = Field(default="https://api.openai.com/v1")
    embedding_api_key: str = Field(default="")
    embedding_model: str = Field(default="text-embedding-3-small")

    # ── ChromaDB ───────────────────────────────
    chroma_persist_dir: str = Field(default="./data/chroma")
    chroma_collection_name: str = Field(default="default_knowledge_base")

    # ── Document Processing ────────────────────
    chunk_size: int = Field(default=1000, ge=100, le=8000)
    chunk_overlap: int = Field(default=200, ge=0, le=2000)
    max_upload_size_mb: int = Field(default=50, ge=1, le=500)

    # ── Retrieval ──────────────────────────────
    top_k: int = Field(default=5, ge=1, le=50)
    similarity_threshold: float = Field(default=0.3, ge=0.0, le=1.0)

    # ── Memory ─────────────────────────────────
    max_history_messages: int = Field(default=20, ge=2, le=100)
    memory_token_budget: int = Field(default=2000, ge=500, le=8000)
    memory_ttl_seconds: int = Field(default=3600, ge=60)
    intent_similarity_threshold: float = Field(default=0.4, ge=0.0, le=1.0)

    # ── Redis (optional) ───────────────────────
    redis_url: str | None = Field(default=None)

    # ── Server ─────────────────────────────────
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000)
    debug: bool = Field(default=False)
    log_level: str = Field(default="INFO")

    # ── System Prompt ──────────────────────────
    system_prompt: str = Field(
        default=(
            "你是一个企业文档助手。你的回答必须基于提供的上下文资料。"
            "当上下文信息不足时，需明确说明无法回答。"
            "引用来源时需注明文档名和页码。"
            "使用与用户问题相同的语言回答。"
            "保持专业、简洁、准确。"
        )
    )

    @field_validator("llm_base_url", "embedding_base_url")
    @classmethod
    def strip_trailing_slash(cls, v: str) -> str:
        return v.rstrip("/")
