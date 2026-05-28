from app.config import settings
from chromadb.utils.embedding_functions import ONNXMiniLM_L6_V2

_embedding_fn = None
_vector_store = None


def _get_embedding_fn():
    global _embedding_fn
    if _embedding_fn is None:
        _embedding_fn = ONNXMiniLM_L6_V2()
    return _embedding_fn


def get_vector_store():
    global _vector_store
    if _vector_store is None:
        import chromadb
        client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
        try:
            _vector_store = client.get_collection(
                name="knowledge_base",
                embedding_function=_get_embedding_fn(),
            )
        except Exception:
            _vector_store = client.create_collection(
                name="knowledge_base",
                embedding_function=_get_embedding_fn(),
            )
    return _vector_store


def add_documents(chunks, document_id: str) -> int:
    collection = get_vector_store()
    ids = [f"{document_id}_chunk_{i}" for i in range(len(chunks))]
    texts = [chunk.page_content for chunk in chunks]
    metadatas = [{"document_id": document_id, "source": chunk.metadata.get("source", ""), "chunk_index": i} for i, chunk in enumerate(chunks)]
    collection.add(documents=texts, metadatas=metadatas, ids=ids)
    return len(chunks)


def similarity_search(query: str, top_k: int = 5):
    collection = get_vector_store()
    results = collection.query(query_texts=[query], n_results=top_k)
    docs = []
    if results and results["documents"] and results["documents"][0]:
        for i, text in enumerate(results["documents"][0]):
            meta = results["metadatas"][0][i] if results.get("metadatas") else {}
            docs.append({"content": text, "metadata": meta})
    return docs


def delete_document(document_id: str):
    collection = get_vector_store()
    try:
        results = collection.get(where={"document_id": document_id})
        if results and results["ids"]:
            collection.delete(ids=results["ids"])
    except Exception:
        pass