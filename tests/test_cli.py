"""CLI 行为测试。"""

import json
import pickle
from pathlib import Path

from typer.testing import CliRunner

import gpl_radar.cli as cli
from gpl_radar.analyzer import tokenize_code_with_lines, compute_rolling_hash


runner = CliRunner()


def _build_db(directory, code, k, keep=None):
    positions = tokenize_code_with_lines(code, "c")
    tokens = [token for token, _ in positions]
    hashes = compute_rolling_hash(tokens, k)
    if keep is not None:
        hashes = hashes[:keep]

    unique_hashes = {hash_value for hash_value, _, _ in hashes}
    entries = {}
    for hash_value, start, end in hashes:
        entries[str(hash_value)] = [
            0,
            positions[start][1],
            positions[end - 1][1],
        ]

    with open(directory / "linux_kernel_hashes.pkl", "wb") as f:
        pickle.dump(unique_hashes, f)
    (directory / "metadata.json").write_text(
        json.dumps(
            {
                "_meta": {"source": "test"},
                "files": ["fixture.c"],
                "entries": entries,
            }
        ),
        encoding="utf-8",
    )


def test_missing_database_exits_nonzero(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "DATA_DIR", tmp_path)
    source = tmp_path / "input.c"
    source.write_text("int main() { return 0; }\n", encoding="utf-8")

    result = runner.invoke(cli.app, [str(source)])

    assert result.exit_code != 0
    assert "generate_db" in result.output


def test_scan_reports_real_source_line_numbers(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "DATA_DIR", tmp_path)
    source = tmp_path / "input.c"
    code = (
        "// line 1\n"
        "// line 2\n"
        "int f(void) {\n"
        "    return 0;\n"
        "}\n"
        "int g(void) {\n"
        "    return 1;\n"
        "}\n"
    )
    source.write_text(code, encoding="utf-8")
    _build_db(tmp_path, code, k=3)

    result = runner.invoke(cli.app, [str(source), "--k", "3"])

    assert result.exit_code == 0, result.output
    positions = tokenize_code_with_lines(code, "c")
    expected = f"行 {positions[0][1]}-{positions[2][1]}"
    assert expected in result.output


def test_threshold_option_changes_verdict(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "DATA_DIR", tmp_path)
    source = Path(__file__).resolve().parent / "fixtures" / "gpl_sample.c"
    code = source.read_text(encoding="utf-8")
    _build_db(tmp_path, code, k=10, keep=1)

    low = runner.invoke(
        cli.app,
        [str(source), "--threshold", "0.01"],
    )
    high = runner.invoke(
        cli.app,
        [str(source), "--threshold", "0.5"],
    )

    assert low.exit_code == 0, low.output
    assert high.exit_code == 0, high.output
    assert "GPL CONTAMINATION DETECTED" in low.output
    assert "GPL CONTAMINATION DETECTED" not in high.output
