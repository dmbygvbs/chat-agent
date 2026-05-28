from app.exceptions import (
    AppError,
    AuthenticationError,
    CollectionNotFoundError,
    ConfigurationError,
    DocumentParseError,
    FileTooLargeError,
    LLMProviderError,
    ProviderTimeoutError,
    RateLimitError,
    SessionError,
    UnsupportedFileTypeError,
    VectorStoreError,
)

ERROR_STATUS_MAP: dict[type[AppError], int] = {
    ConfigurationError: 500,
    UnsupportedFileTypeError: 400,
    FileTooLargeError: 413,
    DocumentParseError: 422,
    VectorStoreError: 502,
    CollectionNotFoundError: 404,
    AuthenticationError: 500,
    RateLimitError: 429,
    ProviderTimeoutError: 504,
    LLMProviderError: 502,
    SessionError: 404,
}
