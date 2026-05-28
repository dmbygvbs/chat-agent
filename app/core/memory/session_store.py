import asyncio
import json
import logging
import time
from collections import defaultdict
from typing import Optional

from app.config import Settings

logger = logging.getLogger(__name__)


class Message:
    """对话消息"""

    __slots__ = ("role", "content", "timestamp")

    def __init__(self, role: str, content: str, timestamp: Optional[float] = None):
        self.role = role  # "user" or "assistant"
        self.content = content
        self.timestamp = timestamp or time.time()

    def to_dict(self) -> dict:
        return {"role": self.role, "content": self.content, "timestamp": self.timestamp}

    @classmethod
    def from_dict(cls, data: dict) -> "Message":
        return cls(role=data["role"], content=data["content"], timestamp=data.get("timestamp", 0))


class InMemorySessionStore:
    """内存会话存储，带 TTL 自动清理"""

    def __init__(self, settings: Settings):
        self._store: defaultdict[str, list[Message]] = defaultdict(list)
        self._ttl = settings.memory_ttl_seconds
        self._cleanup_task: asyncio.Task | None = None

    async def start(self) -> None:
        self._cleanup_task = asyncio.create_task(self._cleanup_loop())

    async def stop(self) -> None:
        if self._cleanup_task:
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass

    async def _cleanup_loop(self) -> None:
        while True:
            await asyncio.sleep(300)  # 每5分钟清理一次
            now = time.time()
            expired = [
                sid
                for sid, msgs in self._store.items()
                if msgs and (now - msgs[-1].timestamp) > self._ttl
            ]
            for sid in expired:
                del self._store[sid]
            if expired:
                logger.info("清理 %d 个过期会话", len(expired))

    async def load(self, session_id: str) -> list[Message]:
        return self._store.get(session_id, [])

    async def save(self, session_id: str, user_msg: str, assistant_msg: str) -> None:
        now = time.time()
        self._store[session_id].append(Message("user", user_msg, now))
        self._store[session_id].append(Message("assistant", assistant_msg, now))

    async def trim(self, session_id: str, keep_count: int) -> None:
        if session_id in self._store:
            self._store[session_id] = self._store[session_id][-keep_count:]

    async def delete(self, session_id: str) -> None:
        self._store.pop(session_id, None)

    async def list_sessions(self) -> list[str]:
        return list(self._store.keys())


class RedisSessionStore:
    """Redis 会话存储（可选）"""

    def __init__(self, redis_url: str, ttl_seconds: int = 3600):
        import redis.asyncio as aioredis

        self._redis = aioredis.from_url(redis_url, decode_responses=True)
        self._ttl = ttl_seconds

    def _key(self, session_id: str) -> str:
        return f"session:{session_id}:messages"

    async def load(self, session_id: str) -> list[Message]:
        raw = await self._redis.get(self._key(session_id))
        if raw is None:
            return []
        data = json.loads(raw)
        return [Message.from_dict(m) for m in data]

    async def save(self, session_id: str, user_msg: str, assistant_msg: str) -> None:
        key = self._key(session_id)
        raw = await self._redis.get(key)
        messages = json.loads(raw) if raw else []
        now = time.time()
        messages.append({"role": "user", "content": user_msg, "timestamp": now})
        messages.append({"role": "assistant", "content": assistant_msg, "timestamp": now})
        await self._redis.set(key, json.dumps(messages, ensure_ascii=False), ex=self._ttl)

    async def trim(self, session_id: str, keep_count: int) -> None:
        key = self._key(session_id)
        raw = await self._redis.get(key)
        if raw is None:
            return
        messages = json.loads(raw)
        await self._redis.set(
            key,
            json.dumps(messages[-keep_count:], ensure_ascii=False),
            ex=self._ttl,
        )

    async def delete(self, session_id: str) -> None:
        await self._redis.delete(self._key(session_id))

    async def list_sessions(self) -> list[str]:
        keys = await self._redis.keys("session:*:messages")
        return [k.split(":")[1] for k in keys]
