"""Unit tests for the strict schema models (T009)."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import ValidationError

from agentstudio_schema.models import AgentDefinition, AgentPackage


def _doc(**spec_overrides: Any) -> dict[str, Any]:
    spec: dict[str, Any] = {
        "model": {"provider": "mock", "name": "mock-model"},
        "instructions": {"text": "Be helpful."},
    }
    spec.update(spec_overrides)
    return {
        "apiVersion": "agentstudio/v1",
        "kind": "Agent",
        "metadata": {"slug": "demo", "name": "Demo"},
        "spec": spec,
    }


def _error_types(data: dict[str, Any], model: type[AgentPackage] = AgentPackage) -> set[str]:
    with pytest.raises(ValidationError) as exc:
        model.model_validate(data)
    return {e["type"] for e in exc.value.errors()}


def test_defaults_materialize() -> None:
    pkg = AgentPackage.model_validate(_doc())
    assert pkg.spec.execution_mode == "autonomous"
    assert pkg.spec.memory.short_term.enabled is True
    assert pkg.spec.memory.short_term.max_messages == 20
    assert pkg.spec.runtime.max_iterations == 10
    assert pkg.spec.runtime.timeout_seconds == 60
    assert pkg.spec.model.temperature is None
    assert pkg.metadata.description == ""
    assert pkg.metadata.labels == {}
    assert pkg.spec.persona.boundaries == []


def test_int_accepted_for_float() -> None:
    pkg = AgentPackage.model_validate(_doc(model={"provider": "p", "name": "m", "temperature": 1}))
    assert pkg.spec.model.temperature == 1.0


@pytest.mark.parametrize("value", ["1", True])
def test_no_coercion_for_numbers(value: Any) -> None:
    data = _doc(runtime={"max_iterations": value})
    assert _error_types(data) == {"int_type"}


@pytest.mark.parametrize(
    ("temperature", "ok"),
    [(0, True), (2, True), (2.0001, False), (-0.1, False), (float("nan"), False)],
)
def test_temperature_bounds(temperature: float, ok: bool) -> None:
    data = _doc(model={"provider": "p", "name": "m", "temperature": temperature})
    if ok:
        AgentPackage.model_validate(data)
    else:
        with pytest.raises(ValidationError):
            AgentPackage.model_validate(data)


@pytest.mark.parametrize(
    ("slug", "ok"),
    [
        ("a", True),
        ("customer-support", True),
        ("a" * 63, True),
        ("a" * 64, False),
        ("-bad", False),
        ("bad-", False),
        ("Bad", False),
        ("has space", False),
    ],
)
def test_slug_pattern(slug: str, ok: bool) -> None:
    data = _doc()
    data["metadata"]["slug"] = slug
    if ok:
        AgentPackage.model_validate(data)
    else:
        assert _error_types(data) == {"string_pattern_mismatch"}


@pytest.mark.parametrize("language", ["vi", "en-US", "zh-Hant-TW"])
def test_language_accepts(language: str) -> None:
    AgentPackage.model_validate(_doc(persona={"language": language}))


@pytest.mark.parametrize("language", ["v", "english language", "en_US"])
def test_language_rejects(language: str) -> None:
    assert _error_types(_doc(persona={"language": language})) == {"string_pattern_mismatch"}


@pytest.mark.parametrize(
    ("section", "value", "error"),
    [
        ("runtime", {"max_iterations": 0}, "greater_than_equal"),
        ("runtime", {"max_iterations": 101}, "less_than_equal"),
        ("runtime", {"timeout_seconds": 3601}, "less_than_equal"),
        ("memory", {"short_term": {"max_messages": 0}}, "greater_than_equal"),
        ("persona", {"boundaries": ["x"] * 51}, "too_long"),
    ],
)
def test_bounds(section: str, value: dict[str, Any], error: str) -> None:
    assert _error_types(_doc(**{section: value})) == {error}


def test_labels_limits() -> None:
    data = _doc()
    data["metadata"]["labels"] = {f"k{i}": "v" for i in range(21)}
    assert "too_long" in _error_types(data)
    data["metadata"]["labels"] = {"Bad Key": "v"}
    assert "string_pattern_mismatch" in _error_types(data)


def test_extra_fields_rejected_everywhere() -> None:
    data = _doc(model={"provider": "p", "name": "m", "temprature": 0.2})
    assert _error_types(data) == {"extra_forbidden"}
    data = _doc()
    data["extra_top"] = 1
    assert _error_types(data) == {"extra_forbidden"}


@pytest.mark.parametrize(
    "instructions",
    [{"source": "a.md", "text": "x"}, {}],
)
def test_instructions_exactly_one(instructions: dict[str, Any]) -> None:
    assert _error_types(_doc(instructions=instructions)) == {"invalid_combination"}


def test_instructions_blank_text() -> None:
    assert _error_types(_doc(instructions={"text": "   \n"})) == {"empty_value"}


def test_definition_rejects_source() -> None:
    data = _doc(instructions={"source": "prompts/system.md"})
    with pytest.raises(ValidationError) as exc:
        AgentDefinition.model_validate(data)
    types = {e["type"] for e in exc.value.errors()}
    assert "extra_forbidden" in types


def test_wrong_kind_and_api_version() -> None:
    data = _doc()
    data["kind"] = "Bot"
    assert _error_types(data) == {"literal_error"}
