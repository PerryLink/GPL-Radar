"""Machine-readable JSON and SARIF 2.1.0 formatters for GPL-Radar scan results."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import ScanResult


def result_to_dict(result: ScanResult) -> dict[str, Any]:
    """Serialize a ScanResult into a stable JSON-compatible dictionary."""
    contaminated = result.similarity >= result.threshold
    return {
        "file_path": result.file_path,
        "contaminated": contaminated,
        "similarity": round(result.similarity, 6),
        "threshold": result.threshold,
        "total_hashes": result.total_hashes,
        "matched_hashes": result.matched_hashes,
        "matches": [
            {
                "hash_value": m.hash_value,
                "start_line": m.start_line,
                "end_line": m.end_line,
                "source": (
                    {
                        "file": m.source_info.file,
                        "start_line": m.source_info.start_line,
                        "end_line": m.source_info.end_line,
                    }
                    if m.source_info is not None
                    else None
                ),
            }
            for m in result.matches
        ],
    }


def format_json(result: ScanResult) -> str:
    """Return a pretty-printed JSON string for a ScanResult."""
    return json.dumps(result_to_dict(result), ensure_ascii=False, indent=2)


def format_sarif(result: ScanResult, version: str = "0.1.0") -> str:
    """Render a ScanResult as a SARIF 2.1.0 log compatible with GitHub Code Scanning."""
    contaminated = result.similarity >= result.threshold
    uri = Path(result.file_path).as_posix()

    sarif_results: list[dict[str, Any]] = []
    if contaminated:
        for m in result.matches:
            src_desc = (
                f" (ref: {m.source_info.file}:{m.source_info.start_line}-{m.source_info.end_line})"
                if m.source_info is not None
                else ""
            )
            sarif_results.append(
                {
                    "ruleId": "GPL-RADAR-001",
                    "level": "error",
                    "message": {
                        "text": (
                            f"Potential GPL-licensed code snippet match "
                            f"(file similarity {result.similarity:.1%} >= {result.threshold:.1%}){src_desc}."
                        )
                    },
                    "locations": [
                        {
                            "physicalLocation": {
                                "artifactLocation": {"uri": uri},
                                "region": {
                                    "startLine": max(1, m.start_line),
                                    "endLine": max(1, m.end_line),
                                },
                            }
                        }
                    ],
                }
            )

    sarif_log = {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "GPL-Radar",
                        "version": version,
                        "rules": [
                            {
                                "id": "GPL-RADAR-001",
                                "name": "GplSnippetContamination",
                                "shortDescription": {
                                    "text": "Potential GPL-licensed code snippet detected via rolling-hash fingerprinting."
                                },
                                "defaultConfiguration": {"level": "error"},
                            }
                        ],
                    }
                },
                "results": sarif_results,
            }
        ],
    }
    return json.dumps(sarif_log, ensure_ascii=False, indent=2)
