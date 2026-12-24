"""Tests for GPL-Radar --format json / sarif and --fail-on-match exit codes."""

import json
import pickle

from typer.testing import CliRunner

import gpl_radar.cli as cli
from gpl_radar.analyzer import compute_rolling_hash, tokenize_code_with_lines

runner = CliRunner()


def _build_db(directory, code, k):
    positions = tokenize_code_with_lines(code, "c")
    tokens = [token for token, _ in positions]
    hashes = compute_rolling_hash(tokens, k)
    unique_hashes = {h for h, _, _ in hashes}
    entries = {
        str(h): [0, positions[start][1], positions[end - 1][1]]
        for h, start, end in hashes
    }
    with open(directory / "linux_kernel_hashes.pkl", "wb") as f:
        pickle.dump(unique_hashes, f)
    (directory / "metadata.json").write_text(
        json.dumps({"_meta": {"source": "test"}, "files": ["fixture.c"], "entries": entries}),
        encoding="utf-8",
    )


def test_json_and_fail_on_match(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "DATA_DIR", tmp_path)
    code = "int f(void) { return 0; }\nint g(void) { return 1; }\n"
    src = tmp_path / "sample.c"
    src.write_text(code, encoding="utf-8")
    _build_db(tmp_path, code, k=3)

    res = runner.invoke(
        cli.app, [str(src), "--k", "3", "--format", "json", "--fail-on-match"]
    )
    assert res.exit_code == 1
    data = json.loads(res.stdout)
    assert data["contaminated"] is True
    assert data["matched_hashes"] > 0


def test_sarif_output_schema(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "DATA_DIR", tmp_path)
    code = "int f(void) { return 0; }\nint g(void) { return 1; }\n"
    src = tmp_path / "sample.c"
    src.write_text(code, encoding="utf-8")
    _build_db(tmp_path, code, k=3)

    res = runner.invoke(cli.app, [str(src), "--k", "3", "--format", "sarif"])
    assert res.exit_code == 0
    sarif = json.loads(res.stdout)
    assert sarif["version"] == "2.1.0"
    assert sarif["runs"][0]["tool"]["driver"]["name"] == "GPL-Radar"
    assert len(sarif["runs"][0]["results"]) > 0
