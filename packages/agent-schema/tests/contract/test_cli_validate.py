"""CLI contract tests for `agentstudio validate` (T013, contracts/cli.md)."""

from __future__ import annotations

import json

from conftest import FIXTURES_DIR, run_cli


def test_valid_package_text() -> None:
    code, out, err = run_cli("validate", str(FIXTURES_DIR / "valid-minimal"))
    assert code == 0, err
    assert out.startswith("VALID  ")
    assert err == ""


def test_invalid_package_text() -> None:
    code, out, _ = run_cli("validate", str(FIXTURES_DIR / "out-of-range"))
    assert code == 1
    lines = out.strip().splitlines()
    assert lines[0].startswith("INVALID  ")
    assert "(1 issue)" in lines[0]
    assert lines[1].startswith("agent.yaml:10:5  spec.model.temperature  out_of_range  ")


def test_invalid_package_json() -> None:
    code, out, _ = run_cli("validate", str(FIXTURES_DIR / "multiple-errors"), "--format", "json")
    assert code == 1
    doc = json.loads(out)
    assert set(doc) == {"valid", "path", "issues"}
    assert doc["valid"] is False
    assert len(doc["issues"]) == 5
    for issue in doc["issues"]:
        assert set(issue) == {"code", "message", "file", "path", "line", "column"}


def test_valid_package_json() -> None:
    code, out, _ = run_cli("validate", str(FIXTURES_DIR / "valid-minimal"), "--format", "json")
    assert code == 0
    assert json.loads(out) == {
        "valid": True,
        "path": str(FIXTURES_DIR / "valid-minimal"),
        "issues": [],
    }


def test_single_file_path_accepted() -> None:
    code, _, err = run_cli("validate", str(FIXTURES_DIR / "valid-minimal" / "agent.yaml"))
    assert code == 0, err


def test_usage_error_exit_code() -> None:
    code, _, err = run_cli("validate")
    assert code == 2
    assert "usage" in err.lower()


def test_unknown_format_is_usage_error() -> None:
    code, _, _ = run_cli("validate", str(FIXTURES_DIR / "valid-minimal"), "--format", "xml")
    assert code == 2


def test_version_flag() -> None:
    code, out, _ = run_cli("--version")
    assert code == 0
    assert "agentstudio" in out
