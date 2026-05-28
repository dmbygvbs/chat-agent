"""文档处理管线测试"""

import tempfile
from pathlib import Path

import pytest

from app.core.document.loader import TextLoader, get_loader
from app.core.document.splitter import create_splitter
from app.config import Settings


class TestTextLoader:
    def test_load_utf8_file(self):
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt", delete=False, encoding="utf-8"
        ) as f:
            f.write("这是测试内容。\n第二行。")
            path = Path(f.name)

        try:
            loader = TextLoader()
            docs = loader.load(path)
            assert len(docs) == 1
            assert "这是测试内容" in docs[0].page_content
            source = docs[0].metadata.get("source", "")
            assert source.endswith(".txt")
        finally:
            path.unlink()

    def test_load_empty_file(self):
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt", delete=False, encoding="utf-8"
        ) as f:
            f.write("   \n  ")
            path = Path(f.name)

        try:
            loader = TextLoader()
            docs = loader.load(path)
            assert len(docs) == 0
        finally:
            path.unlink()


class TestLoaderDispatch:
    def test_get_loader_for_txt(self):
        loader = get_loader(Path("test.txt"))
        assert isinstance(loader, TextLoader)

    def test_get_loader_for_md(self):
        loader = get_loader(Path("doc.md"))
        assert isinstance(loader, TextLoader)

    def test_get_loader_unsupported(self):
        with pytest.raises(ValueError, match="不支持的文件类型"):
            get_loader(Path("test.exe"))


class TestSplitter:
    def test_create_splitter_defaults(self):
        settings = Settings(chunk_size=500, chunk_overlap=50)
        splitter = create_splitter(settings)
        assert splitter._chunk_size == 500
        assert splitter._chunk_overlap == 50

    def test_split_chinese_text(self):
        settings = Settings(chunk_size=200, chunk_overlap=30)
        splitter = create_splitter(settings)
        text = "第一段落。第二段落。第三段落。第四段落。第五段落。第六段落。"
        from langchain_core.documents import Document

        docs = splitter.split_documents([
            Document(page_content=text, metadata={"source": "test.txt"})
        ])
        assert len(docs) > 0
        # 检查分块保留元数据
        for doc in docs:
            assert "source" in doc.metadata


class TestFileUtils:
    def test_safe_filename(self):
        from app.utils.file_utils import safe_filename

        assert safe_filename("test.pdf") == "test"
        assert safe_filename("my document.txt") == "my document"
        assert safe_filename("../../../etc/passwd") == ".._.._.._etc_passwd"

    def test_get_extension(self):
        from app.utils.file_utils import get_file_extension

        assert get_file_extension("test.PDF") == ".pdf"
        assert get_file_extension("doc.DOCX") == ".docx"

    def test_validate_mime(self):
        from app.utils.file_utils import validate_mime_type

        assert validate_mime_type("doc.pdf", "application/pdf") is True
        assert validate_mime_type("doc.pdf", "text/plain") is False
        assert validate_mime_type("unknown.xyz", None) is False
