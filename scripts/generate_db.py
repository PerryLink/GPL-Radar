#!/usr/bin/env python3
"""生成 GPL 代码指纹数据库"""

import pickle
import json
import sys
from pathlib import Path
from typing import Dict, Set

# 添加 src 目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from gpl_radar.analyzer import tokenize_code, compute_rolling_hash
from gpl_radar.models import SourceInfo

try:
    import requests
except ImportError:
    print("错误: 需要安装 requests 库")
    print("运行: pip install requests")
    sys.exit(1)


def download_kernel_file(file_path: str, version: str = "v5.4") -> str:
    """从 GitHub 下载 Linux Kernel 文件"""
    url = f"https://raw.githubusercontent.com/torvalds/linux/{version}/{file_path}"
    print(f"下载: {file_path}")

    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"  警告: 下载失败 - {e}")
        return ""


def main():
    # 读取文件列表
    kernel_files_path = Path(__file__).parent / "kernel_files.txt"
    with open(kernel_files_path) as f:
        file_list = [line.strip() for line in f if line.strip()]

    print(f"准备处理 {len(file_list)} 个文件")

    all_hashes: Set[int] = set()
    metadata: Dict[str, dict] = {}

    # 处理每个文件
    for file_path in file_list:
        code = download_kernel_file(file_path)
        if not code:
            continue

        # 提取 Token 和计算 Hash
        tokens = tokenize_code(code, "c")
        hashes = compute_rolling_hash(tokens, k=10)

        print(f"  生成 {len(hashes)} 个指纹")

        # 添加到集合
        for hash_value, start_idx, end_idx in hashes:
            all_hashes.add(hash_value)

            # 保存元数据(只保存第一次出现的位置)
            if str(hash_value) not in metadata:
                metadata[str(hash_value)] = {
                    "file": file_path,
                    "start_line": start_idx,
                    "end_line": end_idx
                }

    # 保存数据
    data_dir = Path(__file__).parent.parent / "data"
    data_dir.mkdir(exist_ok=True)

    # 保存 Hash 集合
    hash_file = data_dir / "linux_kernel_hashes.pkl"
    with open(hash_file, 'wb') as f:
        pickle.dump(all_hashes, f)
    print(f"\n保存 {len(all_hashes)} 个唯一指纹到 {hash_file}")

    # 保存元数据
    meta_file = data_dir / "metadata.json"
    with open(meta_file, 'w') as f:
        json.dump(metadata, f, indent=2)
    print(f"保存元数据到 {meta_file}")


if __name__ == "__main__":
    main()
