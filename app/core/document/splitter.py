from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import Settings


def create_splitter(settings: Settings) -> RecursiveCharacterTextSplitter:
    """创建中文友好的语义分块器

    分隔符按优先级排列：段落 → 换行 → 中文标点 → 英文标点 → 空格
    """
    separators = [
        "\n\n",
        "\n",
        "。",
        "！",
        "？",
        "；",
        "：",
        "，",
        ". ",
        "! ",
        "? ",
        "; ",
        " ",
        "",
    ]
    return RecursiveCharacterTextSplitter(
        separators=separators,
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        add_start_index=True,
    )
