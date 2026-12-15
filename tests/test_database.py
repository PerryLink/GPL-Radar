"""指纹数据库测试。"""

import json
import pickle

import pytest

from gpl_radar.database import FingerprintDatabase, FingerprintDatabaseError


def _write_db(tmp_path, hashes, metadata):
    db_file = tmp_path / "hashes.pkl"
    meta_file = tmp_path / "metadata.json"
    with open(db_file, "wb") as f:
        pickle.dump(hashes, f)
    meta_file.write_text(json.dumps(metadata), encoding="utf-8")
    return db_file, meta_file


def test_missing_database_is_an_error(tmp_path):
    with pytest.raises(FingerprintDatabaseError) as excinfo:
        FingerprintDatabase(str(tmp_path / "missing.pkl"), str(tmp_path / "missing.json"))
    assert "generate_db" in str(excinfo.value)


def test_empty_database_is_an_error(tmp_path):
    db_file, meta_file = _write_db(
        tmp_path,
        set(),
        {"_meta": {}, "files": ["a.c"], "entries": {"1": [0, 1, 2]}},
    )
    with pytest.raises(FingerprintDatabaseError):
        FingerprintDatabase(str(db_file), str(meta_file))


def test_compact_metadata_source_lookup(tmp_path):
    db_file, meta_file = _write_db(
        tmp_path,
        {123},
        {
            "_meta": {"source": "linux"},
            "files": ["lib/a.c"],
            "entries": {"123": [0, 10, 20]},
        },
    )
    db = FingerprintDatabase(str(db_file), str(meta_file))
    assert db.contains(123)
    info = db.get_source_info(123)
    assert info is not None
    assert info.file == "lib/a.c"
    assert info.start_line == 10
    assert info.end_line == 20


def test_legacy_metadata_source_lookup(tmp_path):
    db_file, meta_file = _write_db(
        tmp_path,
        {456},
        {"456": {"file": "old.c", "start_line": 1, "end_line": 2}},
    )
    db = FingerprintDatabase(str(db_file), str(meta_file))
    assert db.get_source_info(456).file == "old.c"
