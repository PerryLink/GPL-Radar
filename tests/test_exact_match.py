"""测试完全匹配的 GPL 代码检测"""

import pytest
from pathlib import Path
from gpl_radar.analyzer import tokenize_code, compute_rolling_hash


def test_tokenize_c_code():
    """测试 C 代码的 Token 提取"""
    code = """
    int main() {
        int x = 10;
        return x + 5;
    }
    """
    tokens = tokenize_code(code, "c")

    # 应该包含关键字和操作符,但不包含变量名和数字
    assert "int" in tokens
    assert "return" in tokens
    assert "+" in tokens
    # 变量名和数字应该被过滤
    assert "x" not in tokens
    assert "10" not in tokens


def test_rolling_hash():
    """测试 Rolling Hash 计算"""
    tokens = ["int", "main", "(", ")", "{", "return", "0", ";", "}"]
    hashes = compute_rolling_hash(tokens, k=3)

    # 应该生成 len(tokens) - k + 1 个 Hash
    assert len(hashes) == len(tokens) - 3 + 1

    # 每个元素应该是 (hash_value, start_idx, end_idx) 元组
    assert len(hashes[0]) == 3
    assert isinstance(hashes[0][0], int)


def test_empty_code():
    """测试空代码"""
    tokens = tokenize_code("", "c")
    assert len(tokens) == 0

    hashes = compute_rolling_hash([], k=10)
    assert len(hashes) == 0
