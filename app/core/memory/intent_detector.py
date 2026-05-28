import logging

from app.config import Settings
from app.core.memory.session_store import Message

logger = logging.getLogger(__name__)


class IntentDetector:
    """两阶段意图切换检测"""

    def __init__(self, settings: Settings):
        self._threshold = settings.intent_similarity_threshold
        self._embedding_provider = None  # 延迟注入

    def set_embedding_provider(self, provider) -> None:
        self._embedding_provider = provider

    async def should_reset(self, new_question: str, history: list[Message]) -> bool:
        """判断是否应该重置上下文

        返回 True 表示用户切换了新话题，需要裁剪历史。
        """
        user_messages = [m for m in history if m.role == "user"]
        if len(user_messages) < 2:
            return False

        # 阶段一：词汇相似度（快速）
        recent_questions = [m.content for m in user_messages[-3:]]
        if self._lexical_similarity(new_question, recent_questions) < 0.15:
            logger.debug("意图切换（词汇）：用户切换了新话题")
            return True

        # 阶段二：语义相似度（需要 embedding，较慢）
        if self._embedding_provider is not None:
            try:
                recent_two = [m.content for m in user_messages[-2:]]
                if await self._semantic_similarity(new_question, recent_two) < self._threshold:
                    logger.debug("意图切换（语义）：用户切换了新话题")
                    return True
            except Exception:
                logger.warning("语义相似度计算失败，跳过意图检测阶段二", exc_info=True)

        return False

    def _lexical_similarity(self, question: str, history: list[str]) -> float:
        """基于关键词的 Jaccard 相似度"""
        def keywords(text: str) -> set[str]:
            # 简单分词：按标点和空格拆分
            import re
            tokens = re.split(r"[\s，。！？；：、\.,!?;:]+", text.lower())
            return {t for t in tokens if len(t) >= 2}

        q_words = keywords(question)
        if not q_words:
            return 1.0

        scores = []
        for hist in history:
            h_words = keywords(hist)
            if not h_words:
                scores.append(0.0)
                continue
            intersection = q_words & h_words
            union = q_words | h_words
            scores.append(len(intersection) / len(union) if union else 0.0)

        return sum(scores) / len(scores) if scores else 1.0

    async def _semantic_similarity(self, question: str, history: list[str]) -> float:
        """基于向量余弦相似度"""
        import numpy as np

        q_embedding = await self._embedding_provider.embed_query(question)
        h_embeddings = [
            await self._embedding_provider.embed_query(h) for h in history
        ]

        def cosine(a: list[float], b: list[float]) -> float:
            a_np, b_np = np.array(a), np.array(b)
            return float(a_np.dot(b_np) / (np.linalg.norm(a_np) * np.linalg.norm(b_np) + 1e-10))

        scores = [cosine(q_embedding, h) for h in h_embeddings]
        return sum(scores) / len(scores)
