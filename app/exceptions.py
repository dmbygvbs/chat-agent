class AppError(Exception):
    """应用基础异常"""

    def __init__(self, message: str, code: str | None = None):
        self.message = message
        self.code = code or self.__class__.__name__
        super().__init__(message)


class ConfigurationError(AppError):
    """配置错误"""
    pass


# ── Document Processing ────────────────

class DocumentProcessingError(AppError):
    """文档处理异常"""
    pass


class UnsupportedFileTypeError(DocumentProcessingError):
    """不支持的文件类型"""
    pass


class FileTooLargeError(DocumentProcessingError):
    """文件过大"""
    pass


class DocumentParseError(DocumentProcessingError):
    """文档解析失败"""
    pass


# ── Vector Store ────────────────────────

class VectorStoreError(AppError):
    """向量存储异常"""
    pass


class CollectionNotFoundError(VectorStoreError):
    """集合不存在"""
    pass


# ── LLM ─────────────────────────────────

class LLMProviderError(AppError):
    """LLM 调用异常"""
    pass


class AuthenticationError(LLMProviderError):
    """认证失败"""
    pass


class RateLimitError(LLMProviderError):
    """限流"""
    pass


class ProviderTimeoutError(LLMProviderError):
    """LLM 超时"""
    pass


# ── Session ─────────────────────────────

class SessionError(AppError):
    """会话异常"""
    pass
