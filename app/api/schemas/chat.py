from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """对话请求"""
    session_id: str = Field(..., min_length=1, max_length=128, description="会话ID，用于区分不同对话")
    message: str = Field(..., min_length=1, max_length=32768, description="用户输入的问题")
    temperature: float | None = Field(default=None, ge=0.0, le=2.0, description="LLM 温度参数，控制回答的随机性")
    top_k: int | None = Field(default=None, ge=1, le=50, description="检索返回的文档片段数量")


class SourceDocument(BaseModel):
    """引用来源"""
    source: str = Field(..., description="来源文件名")
    page: int | None = Field(default=None, description="来源页码")
    content: str = Field(..., description="文档片段内容摘要")
    score: float = Field(default=0.0, description="相似度分数")


class TokenUsage(BaseModel):
    """Token 用量"""
    prompt_tokens: int = Field(default=0, description="提示词消耗的 token 数")
    completion_tokens: int = Field(default=0, description="回答消耗的 token 数")
    total_tokens: int = Field(default=0, description="总 token 数")


class ChatResponse(BaseModel):
    """对话响应"""
    session_id: str = Field(..., description="会话ID")
    answer: str = Field(..., description="AI 回答内容")
    sources: list[SourceDocument] = Field(default_factory=list, description="引用的知识库文档")
    usage: TokenUsage | None = Field(default=None, description="Token 用量统计")


class SSEEvent(BaseModel):
    """SSE 流式事件"""
    type: str = Field(..., description="事件类型：token / sources / done / error")
    content: str | None = Field(default=None, description="token 内容（type=token 时）")
    message: str | None = Field(default=None, description="错误消息（type=error 时）")
    code: str | None = Field(default=None, description="错误码（type=error 时）")
    documents: list[SourceDocument] | None = Field(default=None, description="引用来源列表（type=sources 时）")
    usage: TokenUsage | None = Field(default=None, description="Token 用量（type=done 时）")
