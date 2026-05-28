import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete
from sqlalchemy.orm import selectinload
from app.models.conversation import Conversation, Message


async def create_conversation(db: AsyncSession, title: str = "新对话", model_id: str = "gpt-4o-mini") -> Conversation:
    conv = Conversation(id=str(uuid.uuid4()), title=title, model_id=model_id)
    db.add(conv)
    await db.commit()
    await db.refresh(conv)
    return conv


async def get_conversation(db: AsyncSession, conv_id: str) -> Conversation | None:
    result = await db.execute(
        select(Conversation).where(Conversation.id == conv_id).options(selectinload(Conversation.messages))
    )
    return result.scalar_one_or_none()


async def list_conversations(db: AsyncSession, limit: int = 50) -> list[Conversation]:
    result = await db.execute(
        select(Conversation).order_by(Conversation.updated_at.desc()).limit(limit)
    )
    return list(result.scalars().all())


async def delete_conversation(db: AsyncSession, conv_id: str) -> bool:
    conv = await get_conversation(db, conv_id)
    if conv is None:
        return False
    await db.delete(conv)
    await db.commit()
    return True


async def add_message(db: AsyncSession, conv_id: str, role: str, content: str) -> Message:
    msg = Message(id=str(uuid.uuid4()), conversation_id=conv_id, role=role, content=content)
    db.add(msg)
    await db.commit()
    await db.refresh(msg)
    return msg


async def get_messages(db: AsyncSession, conv_id: str, limit: int = 100) -> list[Message]:
    result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conv_id)
        .order_by(Message.created_at.asc())
        .limit(limit)
    )
    return list(result.scalars().all())


async def update_conversation_title(db: AsyncSession, conv_id: str, title: str):
    conv = await db.get(Conversation, conv_id)
    if conv:
        conv.title = title
        await db.commit()


async def get_conversation_message_count(db: AsyncSession, conv_id: str) -> int:
    result = await db.execute(
        select(func.count(Message.id)).where(Message.conversation_id == conv_id)
    )
    return result.scalar() or 0
