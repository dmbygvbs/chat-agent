import pytest

from app.config import Settings
from app.core.memory.manager import MemoryManager
from app.core.memory.session_store import Message


class TestMemoryManager:
    @pytest.fixture
    def manager(self):
        settings = Settings(
            max_history_messages=10,
            memory_token_budget=2000,
            memory_ttl_seconds=600,
        )
        return MemoryManager(settings)

    @pytest.mark.asyncio
    async def test_load_empty_session(self, manager):
        history = await manager.load("new-session")
        assert history == []

    @pytest.mark.asyncio
    async def test_save_and_load(self, manager):
        await manager.save("session-1", "你好", "你好，有什么可以帮你？")
        history = await manager.load("session-1")
        assert len(history) == 2
        assert history[0].role == "user"
        assert history[0].content == "你好"
        assert history[1].role == "assistant"

    @pytest.mark.asyncio
    async def test_delete_session(self, manager):
        await manager.save("session-2", "test", "response")
        await manager.delete_session("session-2")
        history = await manager.load("session-2")
        assert history == []

    @pytest.mark.asyncio
    async def test_list_sessions(self, manager):
        await manager.save("session-a", "a", "ra")
        await manager.save("session-b", "b", "rb")
        sessions = await manager.list_sessions()
        assert "session-a" in sessions
        assert "session-b" in sessions


class TestIntentDetector:
    @pytest.fixture
    def detector(self):
        from app.core.memory.intent_detector import IntentDetector

        settings = Settings(intent_similarity_threshold=0.4)
        return IntentDetector(settings)

    @pytest.mark.asyncio
    async def test_short_history_no_reset(self, detector):
        history = [Message("user", "你好")]
        result = await detector.should_reset("新问题", history)
        assert result is False

    @pytest.mark.asyncio
    async def test_same_topic_no_reset(self, detector):
        history = [
            Message("user", "合同期限是多久"),
            Message("assistant", "合同期限为三年"),
            Message("user", "提前终止需要什么条件"),
            Message("assistant", "需要提前60天通知"),
        ]
        result = await detector.should_reset("终止后押金怎么退", history)
        # 词汇层面应该有较高相似度（合同相关）
        assert result is False

    @pytest.mark.asyncio
    async def test_topic_switch_detection(self, detector):
        history = [
            Message("user", "合同期限是多久"),
            Message("assistant", "合同期限为三年"),
            Message("user", "提前终止需要什么条件"),
            Message("assistant", "需要提前60天通知"),
            Message("user", "违约金怎么计算"),
            Message("assistant", "违约金按照..."),
        ]
        # 完全不同的话题
        result = await detector.should_reset("今天天气怎么样", history)
        assert result is True
