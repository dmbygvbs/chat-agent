import pytest
from langchain_core.documents import Document

from app.config import Settings
from app.core.rag.prompt_strategy import PromptStrategy


class TestPromptStrategy:
    def test_format_context_with_docs(self):
        settings = Settings()
        strategy = PromptStrategy(settings)
        docs = [
            Document(
                page_content="这是测试文档内容。",
                metadata={"source": "test.pdf", "page": 1, "score": 0.95},
            ),
            Document(
                page_content="第二段测试内容。",
                metadata={"source": "test.pdf", "page": 2, "score": 0.80},
            ),
        ]
        context = strategy.format_context(docs)
        assert "test.pdf" in context
        assert "第1页" in context
        assert "第2页" in context
        assert "这是测试文档内容" in context
        assert "相关度" in context

    def test_format_context_empty(self):
        settings = Settings()
        strategy = PromptStrategy(settings)
        context = strategy.format_context([])
        assert "无相关文档" in context

    def test_format_history_empty(self):
        settings = Settings()
        strategy = PromptStrategy(settings)
        result = strategy.format_history([])
        assert "对话的开始" in result

    def test_format_history_with_messages(self):
        from app.core.memory.session_store import Message

        settings = Settings()
        strategy = PromptStrategy(settings)
        history = [
            Message("user", "你好"),
            Message("assistant", "你好，有什么可以帮你的？"),
        ]
        result = strategy.format_history(history)
        assert "用户: 你好" in result
        assert "助手: 你好，有什么可以帮你的？" in result

    def test_build_messages_returns_template(self):
        settings = Settings()
        strategy = PromptStrategy(settings)
        template = strategy.build_messages(
            context="测试上下文",
            history="测试历史",
            question="测试问题",
        )
        messages = template.format_messages(
            context="测试上下文",
            history="测试历史",
            question="测试问题",
        )
        assert len(messages) == 3  # system + context + user
        assert "测试上下文" in messages[1].content
        assert messages[2].content == "测试问题"
