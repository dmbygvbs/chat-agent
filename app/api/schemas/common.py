from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    """错误响应"""
    error: str = Field(..., description="错误类型")
    message: str = Field(..., description="错误描述")
    detail: str | None = Field(default=None, description="详细信息")


class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str = Field(..., description="服务状态")
    version: str = Field(default="0.1.0", description="版本号")
    chromadb: str | None = Field(default=None, description="ChromaDB 连接状态")
    redis: str | None = Field(default=None, description="Redis 连接状态")
