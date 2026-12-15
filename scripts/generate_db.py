#!/usr/bin/env python3
"""生成 GPL 代码指纹数据库（Linux Kernel 结构 Token 指纹）。

默认从 GitHub 下载 Linux Kernel 源文件；若网络受限，可通过
``--proxy-prefix`` 或环境变量 ``KERNEL_PROXY_PREFIX`` 指定镜像前缀，
例如 ``--proxy-prefix https://gh-proxy.com/``。
"""

import argparse
import json
import os
import pickle
import sys
import time
from pathlib import Path
from typing import Dict, Set

# 添加 src 目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from gpl_radar.analyzer import tokenize_code_with_lines, compute_rolling_hash

try:
    import requests
except ImportError:
    print("错误: 需要安装 requests 库")
    print("运行: pip install requests")
    sys.exit(1)


RAW_BASE = "https://raw.githubusercontent.com/torvalds/linux"


def download_kernel_file(
    file_path: str,
    version: str = "v5.4",
    proxy_prefix: str = "",
    retries: int = 3,
    timeout: int = 60,
) -> str:
    """从 GitHub（或指定镜像）下载 Linux Kernel 文件。"""
    base = f"{RAW_BASE}/{version}/{file_path}"
    prefix = proxy_prefix.rstrip("/") + "/" if proxy_prefix else ""
    url = f"{prefix}{base}"
    print(f"下载: {file_path}")

    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, timeout=timeout)
            response.raise_for_status()
            return response.text
        except Exception as exc:
            print(f"  警告: 下载失败 ({attempt}/{retries}) - {exc}")
            if attempt < retries:
                time.sleep(2)
    return ""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="生成 GPL-Radar 指纹数据库")
    parser.add_argument("--version", default="v5.4", help="Linux Kernel 标签（默认 v5.4）")
    parser.add_argument("--k", type=int, default=10, help="K-Gram 窗口大小（默认 10）")
    parser.add_argument(
        "--output-dir",
        default=str(Path(__file__).parent.parent / "src" / "gpl_radar" / "data"),
        help="输出目录（默认包内的 src/gpl_radar/data）",
    )
    parser.add_argument(
        "--proxy-prefix",
        default=os.environ.get("KERNEL_PROXY_PREFIX", ""),
        help="下载地址前缀（如 https://gh-proxy.com/），默认直连 GitHub",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    # 读取文件列表
    kernel_files_path = Path(__file__).parent / "kernel_files.txt"
    with open(kernel_files_path) as f:
        file_list = [line.strip() for line in f if line.strip()]

    print(f"准备处理 {len(file_list)} 个文件")

    all_hashes: Set[int] = set()
    entries: Dict[str, list] = {}
    file_index = {path: i for i, path in enumerate(file_list)}
    failed_files = []

    # 处理每个文件
    for file_path in file_list:
        code = download_kernel_file(
            file_path,
            version=args.version,
            proxy_prefix=args.proxy_prefix,
        )
        if not code:
            failed_files.append(file_path)
            continue

        # 提取 Token（保留行号）和计算 Hash
        token_positions = tokenize_code_with_lines(code, "c")
        tokens = [token for token, _ in token_positions]
        hashes = compute_rolling_hash(tokens, k=args.k)

        print(f"  生成 {len(hashes)} 个指纹")

        # 添加到集合
        for hash_value, start_idx, end_idx in hashes:
            all_hashes.add(hash_value)

            # 保存元数据(只保存第一次出现的位置)，行号为源码真实行号。
            # 采用 [文件下标, 起始行, 结束行] 的紧凑格式，避免每个指纹
            # 重复存一遍文件路径，显著缩小 metadata.json。
            if str(hash_value) not in entries:
                entries[str(hash_value)] = [
                    file_index[file_path],
                    token_positions[start_idx][1],
                    token_positions[end_idx - 1][1],
                ]

    if failed_files:
        print(
            f"\n错误: {len(failed_files)} 个文件下载失败，未写入指纹库:\n  "
            + "\n  ".join(failed_files),
            file=sys.stderr,
        )
        return 1

    if not all_hashes:
        print("错误: 没有生成任何指纹，未写入指纹库", file=sys.stderr)
        return 1

    # 记录来源信息（_meta 不是哈希键，不影响查询）
    metadata_doc = {
        "_meta": {
            "source": "linux",
            "kernel_version": args.version,
            "k": args.k,
            "file_list": "scripts/kernel_files.txt",
            "file_count": len(file_list),
            "hash_algorithm": "blake2b-64 + polynomial rolling hash (mod 1e9+7)",
        },
        "files": file_list,
        "entries": entries,
    }

    # 保存数据
    data_dir = Path(args.output_dir)
    data_dir.mkdir(parents=True, exist_ok=True)

    # 保存 Hash 集合
    hash_file = data_dir / "linux_kernel_hashes.pkl"
    with open(hash_file, "wb") as f:
        pickle.dump(all_hashes, f)
    print(f"\n保存 {len(all_hashes)} 个唯一指纹到 {hash_file}")

    # 保存元数据
    meta_file = data_dir / "metadata.json"
    with open(meta_file, "w") as f:
        json.dump(metadata_doc, f, separators=(",", ":"))
    print(f"保存元数据到 {meta_file}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
