import pickle
import json
from pathlib import Path
from typing import Optional, Set
from .models import SourceInfo


class FingerprintDatabase:
    def __init__(self, db_path: str, metadata_path: str):
        self.hashes: Set[int] = set()
        self.metadata = {}

        db_file = Path(db_path)
        if db_file.exists():
            with open(db_file, 'rb') as f:
                self.hashes = pickle.load(f)

        meta_file = Path(metadata_path)
        if meta_file.exists():
            with open(meta_file, 'r') as f:
                self.metadata = json.load(f)

    def contains(self, hash_value: int) -> bool:
        return hash_value in self.hashes

    def get_source_info(self, hash_value: int) -> Optional[SourceInfo]:
        info = self.metadata.get(str(hash_value))
        if info:
            return SourceInfo(**info)
        return None
