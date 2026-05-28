import logging
from typing import AsyncIterator

from langchain_core.documents import Document

from app.config import Settings
from app.core.llm.base import BaseLLMProvider
from app.core.memory.manager import MemoryManager
from app.core.memory.session_store import Message
from app.core.rag.prompt_strategy import PromptStrategy
from app.core.rag.retriever import RetrievalManager
from app.core.streaming.sse import done_event, error_event, sources_event, token_event

logger = logging.getLogger(__name__)

FALLBACK_MESSAGE = (
    "抱歉，我在知识库中没有找到与您问题相关的信息。"
    "请尝试换一种方式提问，或咨询其他话题。"
)


class RAGChain:
    """RAG 链路编排器

    将检索、提示构建、LLM 流式调用、记忆保存串联为完整对话流程。
    """

    def __init__(
        self,
        settings: Settings,
        llm_provider: BaseLLMProvider,
        retriever: RetrievalManager,
        memory_manager: MemoryManager,
        prompt_strategy: PromptStrategy,
    ):
        self._settings = settings
        self._llm = llm_provider
        self._retriever = retriever
        self._memory = memory_manager
        self._prompt = prompt_strategy

    async def stream(
        self, session_id: str, question: str
    ) -> AsyncIterator[dict]:
        """流式执行 RAG 对话

        产出 SSE 事件字典：token, sources, done, error
        """
        try:
            # 1. 加载对话历史
            history = await self._memory.load(session_id)

            # 2. 意图检测
            if await self._memory.intent_detector.should_reset(question, history):
                history = await self._memory.trim_to_summary(session_id)

            # 3. 向量检索
            docs = await self._retriever.retrieve(question)

            # 4. 空检索降级
            if not docs:
                yield token_event(FALLBACK_MESSAGE)
                yield done_event()
                await self._memory.save(session_id, question, FALLBACK_MESSAGE)
                return

            # 5. 构建三层提示
            context = self._prompt.format_context(docs)
            history_str = self._prompt.format_history(history)
            messages = self._prompt.build_messages(
                context=context,
                history=history_str,
                question=question,
            )

            # 6. 转换为人话格式（LangChain 标准 messages 列表）
            formatted = messages.format_messages(
                context=context,
                history=history_str,
                question=question,
            )

            # 7. 流式调用 LLM
            full_response: list[str] = []
            async for token in self._llm.astream(formatted):
                full_response.append(token)
                yield token_event(token)

            answer = "".join(full_response)

            # 8. 推送来源
            yield sources_event(docs)

            # 9. 保存对话
            await self._memory.save(session_id, question, answer)

            # 10. 完成
            yield done_event()

        except Exception as e:
            logger.error("RAG 链路异常: %s", e, exc_info=True)
            yield error_event(str(e))
