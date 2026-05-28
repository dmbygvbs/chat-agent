from langchain_core.documents import Document
from langchain_core.prompts import (
    ChatPromptTemplate,
    HumanMessagePromptTemplate,
    SystemMessagePromptTemplate,
)

from app.config import Settings
from app.core.memory.session_store import Message


class PromptStrategy:
    """三层提示策略构建器

    Layer 1: System Prompt — 角色定义和行为约束
    Layer 2: Context — 检索文档片段 + 对话历史
    Layer 3: User Input — 用户当前问题
    """

    def __init__(self, settings: Settings):
        self._system_prompt = settings.system_prompt

    def build_messages(
        self,
        context: str,
        history: str,
        question: str,
    ) -> ChatPromptTemplate:
        """构建三层提示模板"""
        return ChatPromptTemplate.from_messages(
            [
                SystemMessagePromptTemplate.from_template(self._system_prompt),
                SystemMessagePromptTemplate.from_template(
                    "=== 相关文档上下文 ===\n{context}\n\n"
                    "=== 对话历史 ===\n{history}"
                ),
                HumanMessagePromptTemplate.from_template("{question}"),
            ]
        )

    def format_context(self, docs: list[Document]) -> str:
        """格式化检索到的文档片段为上下文字符串"""
        if not docs:
            return "（无相关文档）"

        parts = []
        for doc in docs:
            source = doc.metadata.get("source", "未知")
            page = doc.metadata.get("page", "")
            score = doc.metadata.get("score", "")
            header = f"[来源: {source}"
            if page:
                header += f", 第{page}页"
            if score:
                header += f", 相关度: {score:.2f}"
            header += "]"
            parts.append(f"{header}\n{doc.page_content}")

        return "\n\n---\n\n".join(parts)

    def format_history(self, history: list[Message]) -> str:
        """格式化对话历史为字符串"""
        if not history:
            return "（这是对话的开始）"

        lines = []
        for m in history:
            role_label = "用户" if m.role == "user" else "助手"
            lines.append(f"{role_label}: {m.content}")
        return "\n".join(lines)
