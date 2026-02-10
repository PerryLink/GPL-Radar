from typing import List, Tuple
from pygments import lex
from pygments.lexers import get_lexer_by_name, guess_lexer
from pygments.token import Token


def tokenize_code(code: str, language: str = None) -> List[str]:
    """提取代码的结构 Token,忽略变量名、字符串、注释"""
    if language:
        lexer = get_lexer_by_name(language)
    else:
        lexer = guess_lexer(code)

    tokens = []
    for token_type, value in lex(code, lexer):
        # 忽略变量名、字符串、数字、注释、空格
        if token_type in Token.Name or \
           token_type in Token.Literal.String or \
           token_type in Token.Literal.Number or \
           token_type in Token.Comment or \
           token_type in Token.Text:
            continue

        # 保留关键字、操作符、标点符号
        if value.strip():
            tokens.append(value.strip())

    return tokens


def compute_rolling_hash(tokens: List[str], k: int = 10) -> List[Tuple[int, int, int]]:
    """计算 Rolling Hash,返回 (hash_value, start_index, end_index)"""
    BASE = 256
    MOD = 10**9 + 7

    if len(tokens) < k:
        return []

    # 计算第一个窗口的 Hash
    hash_value = 0
    base_power = 1
    for i in range(k):
        hash_value = (hash_value * BASE + hash(tokens[i])) % MOD
        if i < k - 1:
            base_power = (base_power * BASE) % MOD

    hashes = [(hash_value, 0, k)]

    # 滚动计算后续窗口
    for i in range(k, len(tokens)):
        # 移除最左边的 Token
        hash_value = (hash_value - hash(tokens[i-k]) * base_power) % MOD
        # 添加新的 Token
        hash_value = (hash_value * BASE + hash(tokens[i])) % MOD
        hashes.append((hash_value, i-k+1, i+1))

    return hashes
