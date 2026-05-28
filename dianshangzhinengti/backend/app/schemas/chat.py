from pydantic import BaseModel


class FileAttachment(BaseModel):
    filename: str
    text: str | None = None
    image_base64: str | None = None
    image_mime: str | None = None


class ChatRequest(BaseModel):
    conversation_id: str | None = None
    message: str
    files: list[FileAttachment] | None = None
