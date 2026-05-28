import logging

from app.config import Settings
from app.core.memory.intent_detector import IntentDetector
from app.core.memory.session_store import InMemorySessionStore, Message, RedisSessionStore
from app.utils.token_utils import estimate_tokens

logger = logging.getLogger(__name__)


class MemoryManager:
    """会话记忆管理器：加载、保存、裁剪、意图检测"""

    def __init__(self, settings: Settings):
        self._settings = settings
        self._max_messages = settings.max_history_messages
        self._token_budget = settings.memory_token_budget
        self._keep_floor = 4

        if settings.redis_url:
            self._store: InMemorySessionStore | RedisSessionStore = RedisSessionStore(
                settings.redis_url, settings.memory_ttl_seconds
            )
        else:
            self._store = InMemorySessionStore(settings)

        self.intent_detector = IntentDetector(settings)

    async def load(self, session_id: str) -> list[Message]:
        return await self._store.load(session_id)

    async def save(self, session_id: str, user_msg: str, assistant_msg: str) -> None:
        await self._store.save(session_id, user_msg, assistant_msg)
        history = await self.load(session_id)
        if len(history) > self._max_messages:
            await self._apply_trim(session_id, history)

    async def _apply_trim(self, session_id: str, history: list[Message]) -> None:
        """裁剪过长的对话历史"""
        while len(history) > self._max_messages:
            history.pop(0)
        while len(history) > self._keep_floor:
            total = sum(estimate_tokens(m.content) for m in history)
            if total <= self._token_budget:
                break
            history.pop(0)
            if history and history[0].role == "assistant":
                history.pop(0)

        await self._store.trim(session_id, len(history))

    async def trim_to_summary(self, session_id: str) -> list[Message]:
        """将历史浓缩为摘要（意图切换时调用）"""
        history = await self.load(session_id)
        if len(history) <= self._keep_floor:
            return history

        topics = [m.content[:50] for m in history if m.role == "user"]
        summary_text = (
            f"先前讨论了以下话题：{'；'.join(topics[-5:])}。"
            "现在用户切换了新的话题。"
        )
        await self._store.trim(session_id, 0)
        await self._store.save(session_id, summary_text, "好的，我们开始新话题。")
        return [Message("assistant", summary_text)]

    async def delete_session(self, session_id: str) -> None:
        await self._store.delete(session_id)

    async def list_sessions(self) -> list[str]:
        return await self._store.list_sessions()
