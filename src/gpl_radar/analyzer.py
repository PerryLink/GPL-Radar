import hashlib
from typing import List, Optional, Tuple

from pygments import lex
from pygments.lexers import get_lexer_by_name, guess_lexer
from pygments.token import Token


MOD = 10**9 + 7
BASE = 256


def _should_keep(token_type) -> bool:
    """只保留关键字、操作符、标点符号"""
    return not (
        token_type in Token.Name
        or token_type in Token.Literal.String
        or token_type in Token.Literal.Number
        or token_type in Token.Comment
        or token_type in Token.Text
    )


def tokenize_code_with_lines(
    code: str, language: Optional[str] = None
) -> List[Tuple[str, int]]:
    """提取结构 Token 并保留其在源码中的起始行号（1-based）。

    忽略变量名、字符串、数字、注释、空格；每个元素为 ``(token, line)``。
    """
    if language:
        lexer = get_lexer_by_name(language)
    else:
        lexer = guess_lexer(code)

    tokens: List[Tuple[str, int]] = []
    line_no = 1
    for token_type, value in lex(code, lexer):
        if _should_keep(token_type):
            stripped = value.strip()
            if stripped:
                # 记录 token 首个非空白字符所在的行
                leading = value[: len(value) - len(value.lstrip())]
                tokens.append((stripped, line_no + leading.count("\n")))
        line_no += value.count("\n")

    return tokens


def tokenize_code(code: str, language: Optional[str] = None) -> List[str]:
    """提取代码的结构 Token,忽略变量名、字符串、注释"""
    return [token for token, _ in tokenize_code_with_lines(code, language)]


def token_hash(token: str) -> int:
    """确定性 Token 指纹。

    不能使用 Python 内置 ``hash()``：字符串 hash 默认按进程随机化，
    生成指纹库与扫描分处两个进程时会永远对不上。
    """
    digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
    return int.from_bytes(digest, "big") % MOD


def compute_rolling_hash(
    tokens: List[str], k: int = 10
) -> List[Tuple[int, int, int]]:
    """计算 Rolling Hash,返回 (hash_value, start_index, end_index)"""

    if len(tokens) < k:
        return []

    # 计算第一个窗口的 Hash
    hash_value = 0
    base_power = 1
    for i in range(k):
        hash_value = (hash_value * BASE + token_hash(tokens[i])) % MOD
        if i < k - 1:
            base_power = (base_power * BASE) % MOD

    hashes = [(hash_value, 0, k)]

    # 滚动计算后续窗口
    for i in range(k, len(tokens)):
        # 移除最左边的 Token
        hash_value = (hash_value - token_hash(tokens[i - k]) * base_power) % MOD
        # 添加新的 Token
        hash_value = (hash_value * BASE + token_hash(tokens[i])) % MOD
        hashes.append((hash_value, i - k + 1, i + 1))

    return hashes
