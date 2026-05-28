import os


SUPPORTED_EXTENSIONS = {
    ".pdf": "pdf",
    ".txt": "txt",
    ".md": "md",
    ".docx": "docx",
}


def get_file_type(filename: str) -> str | None:
    ext = os.path.splitext(filename)[1].lower()
    return SUPPORTED_EXTENSIONS.get(ext)


def load_and_split(file_path: str, file_type: str):
    from langchain_community.document_loaders import (
        PyPDFLoader, TextLoader, UnstructuredMarkdownLoader, Docx2txtLoader,
    )
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    LOADER_MAP = {
        ".pdf": PyPDFLoader,
        ".txt": lambda p: TextLoader(p, encoding="utf-8"),
        ".md": UnstructuredMarkdownLoader,
        ".docx": Docx2txtLoader,
    }

    loader_cls = LOADER_MAP.get("." + file_type)
    if not loader_cls:
        raise ValueError(f"Unsupported file type: {file_type}")

    loader = loader_cls(file_path)
    documents = loader.load()

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", ".", "!", "?", ",", " ", ""],
    )
    chunks = text_splitter.split_documents(documents)

    for i, chunk in enumerate(chunks):
        chunk.metadata["chunk_index"] = i

    return chunks