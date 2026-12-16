"""Public library API: load_package() and normalize() (T038)."""

from __future__ import annotations

import pytest
from conftest import EXAMPLE_DIR, FIXTURES_DIR, GOLDEN_DIR

from agentstudio_schema import (
    AgentDefinition,
    ErrorCode,
    Limits,
    PackageValidationError,
    load_package,
    normalize,
)


def test_load_package_returns_definition() -> None:
    definition = load_package(EXAMPLE_DIR)
    assert isinstance(definition, AgentDefinition)
    assert definition.metadata.slug == "customer-support"


def test_normalize_returns_canonical_json() -> None:
    expected = (GOLDEN_DIR / "customer-support.definition.json").read_text(encoding="utf-8")
    assert normalize(EXAMPLE_DIR) == expected


@pytest.mark.parametrize("func", [load_package, normalize])
def test_invalid_package_raises_with_result(func: object) -> None:
    with pytest.raises(PackageValidationError) as exc:
        func(FIXTURES_DIR / "out-of-range")  # type: ignore[operator]
    assert not exc.value.result.valid
    assert [i.code for i in exc.value.result.issues] == [ErrorCode.OUT_OF_RANGE]
    assert "out_of_range" in str(exc.value)


def test_limits_are_forwarded() -> None:
    with pytest.raises(PackageValidationError) as exc:
        load_package(EXAMPLE_DIR, Limits(max_files=1))
    assert [i.code for i in exc.value.result.issues] == [ErrorCode.TOO_MANY_FILES]
