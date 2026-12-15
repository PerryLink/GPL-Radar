"""跨进程哈希稳定性测试。"""

import json
import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def _hashes_in_subprocess(hash_seed: str) -> str:
    env = os.environ.copy()
    env["PYTHONHASHSEED"] = hash_seed
    env["PYTHONPATH"] = str(ROOT / "src") + os.pathsep + env.get("PYTHONPATH", "")
    script = (
        "import json\n"
        "from gpl_radar.analyzer import tokenize_code, compute_rolling_hash\n"
        "tokens = tokenize_code('int x = 10; return x + 5;', 'c')\n"
        "print(json.dumps([h[0] for h in compute_rolling_hash(tokens, k=3)]))\n"
    )
    return subprocess.check_output(
        [sys.executable, "-c", script], env=env, text=True
    ).strip()


def test_rolling_hash_is_stable_across_processes():
    """生成库与扫描位于不同进程、不同 PYTHONHASHSEED 时指纹必须一致。"""
    results = {seed: _hashes_in_subprocess(seed) for seed in ("0", "1", "12345")}
    values = list(results.values())
    assert values[0] == values[1] == values[2], results
    assert json.loads(values[0]) != []
