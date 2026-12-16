"""JSON Schema contract tests: drift, descriptions, independent validation (T028)."""

from __future__ import annotations

import json
from typing import Any

import pytest
import yaml
from conftest import EXAMPLE_DIR, FIXTURES_DIR, GOLDEN_DIR, PACKAGE_DIR, run_cli
from jsonschema import Draft202012Validator

from agentstudio_schema.schema_export import SCHEMA_FILES, schema_json

SCHEMAS_DIR = PACKAGE_DIR / "schemas"


def _load(form: str) -> dict[str, Any]:
    data: dict[str, Any] = json.loads((SCHEMAS_DIR / SCHEMA_FILES[form]).read_text("utf-8"))
    return data


@pytest.mark.parametrize("form", ["definition", "package"])
def test_committed_schema_is_up_to_date(form: str) -> None:
    committed = (SCHEMAS_DIR / SCHEMA_FILES[form]).read_text(encoding="utf-8")
    assert committed == schema_json(form), (
        f"{SCHEMA_FILES[form]} is stale; regenerate with "
        f"`uv run agentstudio schema --form {form} --output "
        f"packages/agent-schema/schemas/{SCHEMA_FILES[form]}`"
    )


@pytest.mark.parametrize("form", ["definition", "package"])
def test_schema_is_valid_draft_2020_12(form: str) -> None:
    schema = _load(form)
    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert schema["$id"] == f"urn:agentstudio:schema:agent-{form}:v1"
    Draft202012Validator.check_schema(schema)


def _properties(node: Any) -> list[tuple[str, dict[str, Any]]]:
    found: list[tuple[str, dict[str, Any]]] = []
    if isinstance(node, dict):
        for name, prop in (node.get("properties") or {}).items():
            found.append((name, prop))
        for value in node.values():
            found.extend(_properties(value))
    elif isinstance(node, list):
        for value in node:
            found.extend(_properties(value))
    return found


@pytest.mark.parametrize("form", ["definition", "package"])
def test_every_property_has_description(form: str) -> None:
    missing = [name for name, prop in _properties(_load(form)) if not prop.get("description")]
    assert missing == []


def test_example_manifest_valid_against_package_schema() -> None:
    manifest = yaml.safe_load((EXAMPLE_DIR / "agent.yaml").read_text(encoding="utf-8"))
    Draft202012Validator(_load("package")).validate(manifest)


def test_golden_valid_against_definition_schema() -> None:
    golden = json.loads((GOLDEN_DIR / "customer-support.definition.json").read_text("utf-8"))
    Draft202012Validator(_load("definition")).validate(golden)


def test_unknown_field_rejected_by_schema() -> None:
    manifest = yaml.safe_load((FIXTURES_DIR / "unknown-field" / "agent.yaml").read_text("utf-8"))
    errors = list(Draft202012Validator(_load("package")).iter_errors(manifest))
    assert errors


def test_definition_schema_rejects_source() -> None:
    golden = json.loads((GOLDEN_DIR / "customer-support.definition.json").read_text("utf-8"))
    golden["spec"]["instructions"] = {"source": "prompts/system.md"}
    assert list(Draft202012Validator(_load("definition")).iter_errors(golden))


@pytest.mark.parametrize("form", ["definition", "package"])
def test_cli_schema_matches_committed(form: str) -> None:
    code, out, err = run_cli("schema", "--form", form)
    assert code == 0, err
    assert out == (SCHEMAS_DIR / SCHEMA_FILES[form]).read_text(encoding="utf-8")


def test_cli_schema_default_form_is_definition() -> None:
    code, out, _ = run_cli("schema")
    assert code == 0
    assert json.loads(out)["$id"] == "urn:agentstudio:schema:agent-definition:v1"
