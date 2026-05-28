from datetime import datetime

from pydantic import BaseModel, Field


class DocumentUploadResponse(BaseModel):
    """文档上传响应"""
    document_id: str = Field(..., description="文档唯一标识")
    filename: str = Field(..., description="原始文件名")
    chunk_count: int = Field(..., description="分块数量")
    status: str = Field(default="ingested", description="处理状态")


class DocumentInfo(BaseModel):
    """文档信息"""
    document_id: str = Field(..., description="文档唯一标识")
    filename: str = Field(..., description="文件名")
    chunk_count: int = Field(default=0, description="向量分块数量")
    ingested_at: datetime | None = Field(default=None, description="摄入时间")
    status: str = Field(default="ready", description="状态：ready / processing / error")


class DocumentListResponse(BaseModel):
    """文档列表响应"""
    documents: list[DocumentInfo] = Field(default_factory=list, description="文档列表")
    total: int = Field(..., description="文档总数")
