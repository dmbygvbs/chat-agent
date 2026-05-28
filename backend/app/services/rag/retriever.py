from app.services.rag.chroma_store import similarity_search


def retrieve_context(query: str, top_k: int = 5) -> str:
    docs = similarity_search(query, top_k=top_k)
    if not docs:
        return ""

    parts = []
    for i, doc in enumerate(docs, 1):
        source = doc["metadata"].get("source", "未知来源")
        parts.append(f"[片段 {i} | 来源: {source}]\n{doc['content']}")

    return "\n\n".join(parts)


def build_rag_prompt(user_message: str, context: str) -> str:
    if not context:
        return user_message

    return (
        "以下是从知识库检索到的参考资料，请优先参考：\n\n"
        f"=== 参考资料 ===\n{context}\n=== 参考资料结束 ===\n\n"
        "请结合参考资料和你的知识回答用户问题。如果参考资料不足，可以补充你的知识，但需说明哪些内容来自知识库、哪些来自你的知识。\n\n"
        f"用户问题：{user_message}"
    )