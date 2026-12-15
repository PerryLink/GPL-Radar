from dataclasses import dataclass
from typing import Optional, List


@dataclass
class SourceInfo:
    file: str
    start_line: int
    end_line: int


@dataclass
class Match:
    hash_value: int
    start_line: int
    end_line: int
    source_info: Optional[SourceInfo]


@dataclass
class ScanResult:
    file_path: str
    total_hashes: int
    matched_hashes: int
    similarity: float
    matches: List[Match]
    threshold: float = 0.8
