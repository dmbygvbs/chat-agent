import logging
from pathlib import Path
from typing import Protocol

from langchain_core.documents import Document

logger = logging.getLogger(__name__)


class DocumentLoader(Protocol):
    """文档加载器协议"""

    def load(self, file_path: Path) -> list[Document]: ...


class PDFLoader:
    """PDF 文档加载器，逐页提取文本并保留页码元数据"""

    def load(self, file_path: Path) -> list[Document]:
        import fitz  # PyMuPDF

        docs: list[Document] = []
        doc = fitz.open(str(file_path))
        try:
            for page_num in range(doc.page_count):
                page = doc[page_num]
                text = page.get_text()
                if text.strip():
                    docs.append(
                        Document(
                            page_content=text,
                            metadata={
                                "source": file_path.name,
                                "page": page_num + 1,
                                "total_pages": doc.page_count,
                                "file_type": "pdf",
                            },
                        )
                    )
        finally:
            doc.close()
        logger.info("PDF %s: 提取 %d 页", file_path.name, len(docs))
        return docs


class WordLoader:
    """Word 文档加载器，提取段落文本"""

    def load(self, file_path: Path) -> list[Document]:
        from docx import Document as DocxDocument

        doc = DocxDocument(str(file_path))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        text = "\n".join(paragraphs)
        if not text.strip():
            return []
        logger.info("Word %s: 提取 %d 段落", file_path.name, len(paragraphs))
        return [
            Document(
                page_content=text,
                metadata={
                    "source": file_path.name,
                    "page": 1,
                    "total_pages": 1,
                    "file_type": "docx",
                },
            )
        ]


class TextLoader:
    """纯文本加载器，自动检测 UTF-8 / GBK 编码"""

    def load(self, file_path: Path) -> list[Document]:
        encodings = ["utf-8", "gbk", "gb2312", "latin-1"]
        for enc in encodings:
            try:
                text = file_path.read_text(encoding=enc)
                break
            except (UnicodeDecodeError, UnicodeError):
                continue
        else:
            logger.warning("%s: 无法检测编码，使用 latin-1 兜底", file_path.name)
            text = file_path.read_text(encoding="latin-1")

        if not text.strip():
            return []
        return [
            Document(
                page_content=text,
                metadata={
                    "source": file_path.name,
                    "page": 1,
                    "total_pages": 1,
                    "file_type": "txt",
                },
            )
        ]


LOADER_MAP: dict[str, type[DocumentLoader]] = {
    ".pdf": PDFLoader,
    ".docx": WordLoader,
    ".doc": WordLoader,
    ".txt": TextLoader,
    ".md": TextLoader,
}


def get_loader(file_path: Path) -> DocumentLoader:
    """根据文件扩展名获取对应的加载器"""
    ext = file_path.suffix.lower()
    loader_cls = LOADER_MAP.get(ext)
    if loader_cls is None:
        raise ValueError(f"不支持的文件类型: {ext}")
    return loader_cls()
