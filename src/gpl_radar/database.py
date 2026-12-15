import pickle
import json
from pathlib import Path
from typing import Optional, Set
from .models import SourceInfo


class FingerprintDatabaseError(Exception):
    """指纹库缺失或损坏"""


class FingerprintDatabase:
    def __init__(self, db_path: str, metadata_path: str):
        self.hashes: Set[int] = set()
        self.metadata = {}
        self.files = None
        self.entries = None

        db_file = Path(db_path)
        meta_file = Path(metadata_path)

        if not db_file.exists() or not meta_file.exists():
            missing = [str(p) for p in (db_file, meta_file) if not p.exists()]
            raise FingerprintDatabaseError(
                "指纹库文件缺失: " + ", ".join(missing) + "\n"
                "请先生成指纹库: python scripts/generate_db.py\n"
                "（需要联网下载 Linux Kernel 源文件；详见 README 的 Fingerprint database 章节）"
            )

        try:
            with open(db_file, 'rb') as f:
                self.hashes = pickle.load(f)
            with open(meta_file, 'r') as f:
                metadata_data = json.load(f)
        except Exception as exc:
            raise FingerprintDatabaseError(
                f"无法读取指纹库 {db_file}: {exc}"
            ) from exc

        if not isinstance(self.hashes, (set, frozenset)) or not self.hashes:
            raise FingerprintDatabaseError(
                f"指纹库 {db_file} 为空或格式不正确。\n"
                "请重新生成: python scripts/generate_db.py"
            )

        # 新格式: {"_meta": ..., "files": [...], "entries": {hash: [file_idx, start, end]}}
        # 兼容旧格式: {hash: {"file": ..., "start_line": ..., "end_line": ...}}
        if (
            isinstance(metadata_data, dict)
            and "entries" in metadata_data
            and "files" in metadata_data
        ):
            self.files = metadata_data["files"]
            self.entries = metadata_data["entries"]
            if not self.entries:
                raise FingerprintDatabaseError(
                    f"指纹库元数据 {meta_file} 为空。\n"
                    "请重新生成: python scripts/generate_db.py"
                )
        else:
            self.metadata = metadata_data if isinstance(metadata_data, dict) else {}

    def contains(self, hash_value: int) -> bool:
        return hash_value in self.hashes

    def get_source_info(self, hash_value: int) -> Optional[SourceInfo]:
        key = str(hash_value)
        if self.entries is not None:
            entry = self.entries.get(key)
            if not entry:
                return None
            file_idx, start_line, end_line = entry
            file_name = self.files[file_idx] if isinstance(file_idx, int) else file_idx
            return SourceInfo(
                file=file_name, start_line=start_line, end_line=end_line
            )

        info = self.metadata.get(key)
        if isinstance(info, dict):
            return SourceInfo(**info)
        return None
