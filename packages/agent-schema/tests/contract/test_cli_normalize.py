"""CLI contract tests for `agentstudio normalize` (T024, contracts/cli.md)."""

from __future__ import annotations

from pathlib import Path

from conftest import EXAMPLE_DIR, FIXTURES_DIR, GOLDEN_DIR, run_cli

GOLDEN = GOLDEN_DIR / "customer-support.definition.json"


def test_normalize_to_stdout() -> None:
    code, out, err = run_cli("normalize", str(EXAMPLE_DIR))
    assert code == 0, err
    assert out == GOLDEN.read_text(encoding="utf-8")


def test_normalize_to_output_file(tmp_path: Path) -> None:
    target = tmp_path / "out.json"
    code, out, _ = run_cli("normalize", str(EXAMPLE_DIR), "--output", str(target))
    assert code == 0
    assert out == ""
    assert target.read_text(encoding="utf-8") == GOLDEN.read_text(encoding="utf-8")


def test_normalize_invalid_writes_nothing(tmp_path: Path) -> None:
    target = tmp_path / "out.json"
    code, out, err = run_cli(
        "normalize", str(FIXTURES_DIR / "multiple-errors"), "--output", str(target)
    )
    assert code == 1
    assert out == ""
    assert not target.exists()
    assert "INVALID" in err
    assert "invalid_format" in err


def test_normalize_unwritable_output_is_system_error(tmp_path: Path) -> None:
    target = tmp_path / "missing-dir" / "out.json"
    code, _, err = run_cli("normalize", str(EXAMPLE_DIR), "--output", str(target))
    assert code == 2
    assert "error" in err.lower()
