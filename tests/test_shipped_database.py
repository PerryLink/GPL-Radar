"""随包指纹库可用性测试。"""

from pathlib import Path

from gpl_radar.analyzer import tokenize_code_with_lines, compute_rolling_hash
from gpl_radar.database import FingerprintDatabase


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "src" / "gpl_radar" / "data"


def _database():
    return FingerprintDatabase(
        str(DATA_DIR / "linux_kernel_hashes.pkl"),
        str(DATA_DIR / "metadata.json"),
    )


def test_bundled_database_exists_and_is_not_empty():
    db = _database()
    assert len(db.hashes) > 1000
    assert db.entries
    assert db.files


def test_bundled_database_matches_real_kernel_snippet():
    db = _database()
    code = (ROOT / "tests" / "fixtures" / "structural_sample.c").read_text(
        encoding="utf-8"
    )
    positions = tokenize_code_with_lines(code, "c")
    hashes = compute_rolling_hash([token for token, _ in positions], k=10)

    matched = [value for value, _, _ in hashes if db.contains(value)]
    assert len(hashes) > 0
    assert matched
    info = db.get_source_info(matched[0])
    assert info is not None
    assert info.file in db.files
