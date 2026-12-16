"""Validator tests driven by fixture expectations (T012, T018)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from conftest import EXAMPLE_DIR, FIXTURES_DIR, MINIMAL_MANIFEST, PackageBuilder

from agentstudio_schema import validate_package
from agentstudio_schema.issues import ErrorCode, ValidationIssue

STATIC_CASES = sorted(p.name for p in FIXTURES_DIR.iterdir() if (p / "expected.json").is_file())


def _expected(case: str) -> list[dict[str, Any]]:
    data = json.loads((FIXTURES_DIR / case / "expected.json").read_text(encoding="utf-8"))
    issues: list[dict[str, Any]] = data["issues"]
    return issues


def _matches(issue: ValidationIssue, exp: dict[str, Any]) -> bool:
    if issue.code.value != exp["code"] or issue.path != exp["path"]:
        return False
    if issue.file != exp["file"]:
        return False
    if "line" in exp and issue.line != exp["line"]:
        return False
    return not ("column" in exp and issue.column != exp["column"])


@pytest.mark.parametrize("case", STATIC_CASES)
def test_fixture_expectations(case: str) -> None:
    result = validate_package(FIXTURES_DIR / case)
    expected = _expected(case)
    actual = list(result.issues)
    assert result.valid is (not expected), actual
    assert len(actual) == len(expected), [i.to_dict() for i in actual]
    for exp in expected:
        assert any(_matches(i, exp) for i in actual), (exp, [i.to_dict() for i in actual])


def test_valid_result_carries_definition() -> None:
    result = validate_package(FIXTURES_DIR / "valid-minimal")
    assert result.valid
    assert result.definition is not None
    assert result.definition.spec.instructions.text == "You are a minimal test agent.\n"


def test_unknown_field_suggests_close_match() -> None:
    result = validate_package(FIXTURES_DIR / "unknown-field")
    (issue,) = result.issues
    assert "temperature" in issue.message


def test_multiple_errors_reported_in_one_run() -> None:
    result = validate_package(FIXTURES_DIR / "multiple-errors")
    assert len(result.issues) == 5


def test_issue_order_is_deterministic() -> None:
    first = validate_package(FIXTURES_DIR / "multiple-errors").issues
    second = validate_package(FIXTURES_DIR / "multiple-errors").issues
    assert first == second
    assert list(first) == sorted(first, key=ValidationIssue.sort_key)


def test_fatal_issue_stops_validation(make_package: PackageBuilder) -> None:
    root = make_package({"agent.yaml": "apiVersion: agentstudio/v9\nkind: Nope\nspec: 1\n"})
    result = validate_package(root)
    assert [i.code for i in result.issues] == [ErrorCode.UNSUPPORTED_API_VERSION]


def test_encoding_error(make_package: PackageBuilder) -> None:
    root = make_package({"agent.yaml": "name: caf\xe9\n".encode("latin-1")})
    result = validate_package(root)
    assert [i.code for i in result.issues] == [ErrorCode.ENCODING_ERROR]


def test_package_not_found(tmp_path: Path) -> None:
    result = validate_package(tmp_path / "does-not-exist")
    assert [i.code for i in result.issues] == [ErrorCode.PACKAGE_NOT_FOUND]


def test_single_manifest_file_input(make_package: PackageBuilder) -> None:
    root = make_package({"custom-name.yaml": MINIMAL_MANIFEST})
    assert validate_package(root / "custom-name.yaml").valid


def test_manifest_file_with_disallowed_suffix(make_package: PackageBuilder) -> None:
    root = make_package({"agent.toml": MINIMAL_MANIFEST})
    result = validate_package(root / "agent.toml")
    assert [i.code for i in result.issues] == [ErrorCode.FILE_TYPE_NOT_ALLOWED]


def test_json_manifest_valid(make_package: PackageBuilder) -> None:
    doc = {
        "apiVersion": "agentstudio/v1",
        "kind": "Agent",
        "metadata": {"slug": "json-agent", "name": "JSON Agent"},
        "spec": {
            "model": {"provider": "mock", "name": "m"},
            "instructions": {"text": "Hi."},
        },
    }
    root = make_package({"agent.json": json.dumps(doc)})
    assert validate_package(root).valid


def test_json_rejects_nan(make_package: PackageBuilder) -> None:
    root = make_package({"agent.json": '{"apiVersion": NaN}'})
    result = validate_package(root)
    assert [i.code for i in result.issues] == [ErrorCode.PARSE_ERROR]


def test_example_customer_support_is_valid() -> None:
    result = validate_package(EXAMPLE_DIR)
    assert result.valid, [i.to_dict() for i in result.issues]
