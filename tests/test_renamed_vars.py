"""测试变量重命名后的代码检测"""

import pytest
from gpl_radar.analyzer import tokenize_code, compute_rolling_hash


def test_renamed_variables_same_structure():
    """测试变量重命名后,结构 Token 应该相同"""

    code1 = """
    int calculate(int x, int y) {
        int result = x + y;
        return result;
    }
    """

    code2 = """
    int calculate(int a, int b) {
        int sum = a + b;
        return sum;
    }
    """

    tokens1 = tokenize_code(code1, "c")
    tokens2 = tokenize_code(code2, "c")

    # 结构 Token 应该完全相同(因为只是变量名不同)
    assert tokens1 == tokens2


def test_renamed_variables_same_hash():
    """测试变量重命名后,Hash 值应该相同"""

    code1 = "int x = 10; return x + 5;"
    code2 = "int y = 20; return y + 5;"

    tokens1 = tokenize_code(code1, "c")
    tokens2 = tokenize_code(code2, "c")

    hashes1 = compute_rolling_hash(tokens1, k=3)
    hashes2 = compute_rolling_hash(tokens2, k=3)

    # Hash 值应该相同
    hash_values1 = [h[0] for h in hashes1]
    hash_values2 = [h[0] for h in hashes2]
    assert hash_values1 == hash_values2


def test_different_structure_different_hash():
    """测试不同结构的代码应该有不同的 Hash"""

    code1 = "if (x > 0) { return 1; }"
    code2 = "while (x > 0) { return 1; }"

    tokens1 = tokenize_code(code1, "c")
    tokens2 = tokenize_code(code2, "c")

    # 结构不同,Token 应该不同
    assert tokens1 != tokens2
