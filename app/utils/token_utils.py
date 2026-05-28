"""Token 计数和裁剪工具"""

import tiktoken

# 使用 cl100k_base 编码（GPT-4/GPT-3.5 通用）
_ENCODING = tiktoken.get_encoding("cl100k_base")

# 中文/日文/韩文的大致比例：1 字符 ≈ 2-3 tokens
_CJK_FACTOR = 2.5


def count_tokens(text: str) -> int:
    """使用 tiktoken 精确计算 token 数"""
    return len(_ENCODING.encode(text))


def estimate_tokens(text: str) -> int:
    """快速估算 token 数

    对于纯中文文本使用字符比例，英文使用 tiktoken 精确计算。
    """
    # 检测是否主要为 CJK 文本
    cjk_count = sum(1 for c in text if "一" <= c <= "鿿")
    if cjk_count > len(text) * 0.5:
        return int(len(text) * _CJK_FACTOR)
    return count_tokens(text)


def trim_to_token_budget(
    text: str, max_tokens: int, from_end: bool = True
) -> str:
    """将文本裁剪到 token 预算以内

    Args:
        text: 待裁剪文本
        max_tokens: 最大 token 数
        from_end: True=保留末尾, False=保留开头
    """
    if estimate_tokens(text) <= max_tokens:
        return text

    # 二分查找裁剪位置
    lo, hi = 0, len(text)
    while lo < hi:
        mid = (lo + hi) // 2
        if from_end:
            candidate = text[-mid:] if mid > 0 else ""
        else:
            candidate = text[:mid]
        if estimate_tokens(candidate) <= max_tokens:
            lo = mid + 1
        else:
            hi = mid
    lo = max(0, lo - 1)

    if from_end:
        return text[-lo:] if lo > 0 else text[-100:]
    return text[:lo]
