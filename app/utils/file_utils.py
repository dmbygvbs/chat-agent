"""文件处理工具"""

import re
from pathlib import Path

ALLOWED_MIME_TYPES: dict[str, list[str]] = {
    ".pdf": ["application/pdf"],
    ".docx": [
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ],
    ".doc": ["application/msword"],
    ".txt": ["text/plain"],
    ".md": ["text/markdown", "text/plain"],
}

MAX_UPLOAD_SIZE = 50 * 1024 * 1024  # 50MB


def safe_filename(original: str) -> str:
    """生成安全文件名，移除特殊字符"""
    name = Path(original).stem
    name = re.sub(r"[^\w一-鿿\-_ ]", "_", name)
    return name.strip() or "unnamed"


def get_file_extension(filename: str) -> str:
    """安全获取文件扩展名（小写）"""
    return Path(filename).suffix.lower()


def validate_mime_type(filename: str, content_type: str | None) -> bool:
    """校验文件类型是否允许"""
    ext = get_file_extension(filename)
    allowed = ALLOWED_MIME_TYPES.get(ext, [])
    if not allowed:
        return False
    if content_type is None:
        return True
    return content_type in allowed


def validate_file_size(size: int, max_size: int = MAX_UPLOAD_SIZE) -> bool:
    """校验文件大小"""
    return 0 < size <= max_size
