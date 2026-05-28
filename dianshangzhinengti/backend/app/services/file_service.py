import base64
from pathlib import Path

TEXT_TYPES = {
    ".txt", ".md", ".py", ".js", ".ts", ".json",
    ".csv", ".html", ".css", ".sql", ".xml", ".yaml", ".yml",
    ".log", ".cfg", ".ini", ".toml",
}

IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp"}

MAX_TEXT_SIZE = 50 * 1024  # 纯文本文件上限 50KB
MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 图片上限 5MB


class FileExtractResult:
    """文件提取结果，区分文本文件和图片文件。"""

    def __init__(
        self,
        filename: str,
        text: str | None = None,
        image_base64: str | None = None,
        image_mime: str | None = None,
    ):
        self.filename = filename
        self.text = text
        self.image_base64 = image_base64
        self.image_mime = image_mime

    @property
    def is_image(self) -> bool:
        return self.image_base64 is not None

    def to_dict(self) -> dict:
        d: dict = {"filename": self.filename}
        if self.text is not None:
            d["text"] = self.text
        if self.image_base64 is not None:
            d["image_base64"] = self.image_base64
            d["image_mime"] = self.image_mime
        return d


def extract_file(filename: str, content: bytes) -> FileExtractResult:
    """从上传文件提取文本或图片 base64。"""
    suffix = Path(filename).suffix.lower()

    if suffix in TEXT_TYPES:
        if len(content) > MAX_TEXT_SIZE:
            content = content[:MAX_TEXT_SIZE]
        return FileExtractResult(
            filename=filename,
            text=_read_text(content),
        )

    if suffix == ".pdf":
        text = _read_pdf(content)
        return FileExtractResult(filename=filename, text=text)

    if suffix == ".docx":
        text = _read_docx(content)
        return FileExtractResult(filename=filename, text=text)

    if suffix in IMAGE_TYPES:
        if len(content) > MAX_IMAGE_BYTES:
            raise ValueError("图片文件过大，最大支持 5MB")
        b64 = base64.b64encode(content).decode("ascii")
        mime = _image_mime(suffix)
        return FileExtractResult(
            filename=filename,
            image_base64=b64,
            image_mime=mime,
        )

    raise ValueError(f"不支持的文件类型: {suffix}")


def _image_mime(suffix: str) -> str:
    return {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".gif": "image/gif",
        ".webp": "image/webp",
        ".bmp": "image/bmp",
    }.get(suffix, "application/octet-stream")


def _read_text(content: bytes) -> str:
    try:
        return content.decode("utf-8")
    except UnicodeDecodeError:
        return content.decode("gbk", errors="replace")


def _read_pdf(content: bytes) -> str:
    from io import BytesIO

    from PyPDF2 import PdfReader

    reader = PdfReader(BytesIO(content))
    parts = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            parts.append(text)
    return "\n\n".join(parts) or "(PDF 文件中未提取到文字)"


def _read_docx(content: bytes) -> str:
    from io import BytesIO

    from docx import Document

    doc = Document(BytesIO(content))
    parts = [p.text for p in doc.paragraphs if p.text.strip()]
    return "\n".join(parts) or "(DOCX 文件中未提取到文字)"
