"""Normalization tests: inlining, defaults, determinism, idempotence (T023, SC-004)."""

from __future__ import annotations

import json
from pathlib import Path

from conftest import EXAMPLE_DIR, FIXTURES_DIR, GOLDEN_DIR, PackageBuilder

from agentstudio_schema import to_canonical_json, validate_package

GOLDEN = GOLDEN_DIR / "customer-support.definition.json"


def _normalize(path: Path) -> str:
    result = validate_package(path)
    assert result.valid, [i.to_dict() for i in result.issues]
    assert result.definition is not None
    return to_canonical_json(result.definition)


def test_example_matches_golden() -> None:
    assert _normalize(EXAMPLE_DIR) == GOLDEN.read_text(encoding="utf-8")


def test_instructions_inlined_and_no_paths() -> None:
    output = _normalize(EXAMPLE_DIR)
    doc = json.loads(output)
    assert set(doc["spec"]["instructions"]) == {"text"}
    assert doc["spec"]["instructions"]["text"].startswith("# Vai trò")
    assert "source" not in output
    assert "prompts/" not in output


def test_defaults_materialized() -> None:
    doc = json.loads(_normalize(FIXTURES_DIR / "valid-minimal"))
    spec = doc["spec"]
    assert spec["execution_mode"] == "autonomous"
    assert spec["memory"] == {"short_term": {"enabled": True, "max_messages": 20}}
    assert spec["runtime"] == {"max_iterations": 10, "timeout_seconds": 60}
    assert spec["model"]["temperature"] is None
    assert spec["persona"]["boundaries"] == []
    assert doc["metadata"]["labels"] == {}
    assert doc["metadata"]["version"] is None


def test_bom_and_crlf_normalized(make_package: PackageBuilder) -> None:
    manifest = (FIXTURES_DIR / "valid-minimal" / "agent.yaml").read_text(encoding="utf-8")
    root = make_package(
        {"agent.yaml": manifest, "prompts/system.md": b"\xef\xbb\xbfLine one\r\nLine two\rEnd\r\n"}
    )
    doc = json.loads(_normalize(root))
    assert doc["spec"]["instructions"]["text"] == "Line one\nLine two\nEnd\n"


def test_deterministic_over_ten_runs() -> None:
    outputs = {_normalize(EXAMPLE_DIR) for _ in range(10)}
    assert len(outputs) == 1


def test_idempotent(tmp_path: Path) -> None:
    first = _normalize(EXAMPLE_DIR)
    normalized_file = tmp_path / "definition.json"
    normalized_file.write_text(first, encoding="utf-8")
    assert _normalize(normalized_file) == first


def test_canonical_format() -> None:
    output = _normalize(EXAMPLE_DIR)
    assert output.endswith("}\n")
    assert "\r" not in output
    assert "Trợ lý" in output  # UTF-8, not \u escapes
    doc = json.loads(output)
    assert output == json.dumps(doc, sort_keys=True, indent=2, ensure_ascii=False) + "\n"


def test_invalid_package_has_no_definition() -> None:
    result = validate_package(FIXTURES_DIR / "multiple-errors")
    assert not result.valid
    assert result.definition is None
