"""Every error code is documented and exercised by at least one test (T032, SC-002)."""

from __future__ import annotations

import json
import re

from conftest import FIXTURES_DIR, REPO_ROOT, TESTS_DIR

from agentstudio_schema.issues import FATAL_CODES, ErrorCode

CONTRACT = REPO_ROOT / "specs" / "001-agent-definition-schema" / "contracts" / "error-codes.md"
_ROW = re.compile(r"^\|\s*`(?P<code>[a-z_]+)`\s*\|\s*(?P<fatal>[^|]+)\|")


def _contract_rows() -> dict[str, str]:
    rows: dict[str, str] = {}
    for line in CONTRACT.read_text(encoding="utf-8").splitlines():
        match = _ROW.match(line)
        if match:
            rows[match["code"]] = match["fatal"].strip()
    return rows


def test_enum_matches_contract_table() -> None:
    assert set(_contract_rows()) == {c.value for c in ErrorCode}


def test_fatal_set_matches_contract_table() -> None:
    contract_fatal = {code for code, fatal in _contract_rows().items() if fatal == "yes"}
    assert contract_fatal == {c.value for c in FATAL_CODES}


def _codes_in_fixtures() -> set[str]:
    codes: set[str] = set()
    for expected in FIXTURES_DIR.glob("*/expected.json"):
        for issue in json.loads(expected.read_text(encoding="utf-8"))["issues"]:
            codes.add(issue["code"])
    return codes


def _codes_asserted_in_tests() -> set[str]:
    """Codes referenced as ``ErrorCode.NAME`` in test modules (generated cases)."""
    names: set[str] = set()
    for module in TESTS_DIR.rglob("test_*.py"):
        if module.name == "test_error_code_coverage.py":
            continue
        names.update(re.findall(r"ErrorCode\.([A-Z_]+)", module.read_text(encoding="utf-8")))
    return {ErrorCode[name].value for name in names}


def test_every_code_is_exercised() -> None:
    covered = _codes_in_fixtures() | _codes_asserted_in_tests()
    missing = sorted(c.value for c in ErrorCode if c.value not in covered)
    assert missing == []
