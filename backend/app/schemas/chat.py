from pydantic import BaseModel, Field
from datetime import datetime


class MessageOut(BaseModel):
    id: str
    conversation_id: str
    role: str
    content: str
    created_at: datetime

    class Config:
        from_attributes = True


class ConversationOut(BaseModel):
    id: str
    title: str
    model_id: str
    created_at: datetime
    updated_at: datetime
    message_count: int = 0

    class Config:
        from_attributes = True


class ConversationDetail(BaseModel):
    id: str
    title: str
    model_id: str
    created_at: datetime
    updated_at: datetime
    messages: list[MessageOut]

    class Config:
        from_attributes = True


class ConversationCreate(BaseModel):
    title: str = "新对话"
    model_id: str = "gpt-4o-mini"


class ChatRequest(BaseModel):
    conversation_id: str
    message: str
    model_id: str = "gpt-4o-mini"


class ModelInfo(BaseModel):
    id: str
    name: str
    provider: str
