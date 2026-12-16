"""JSON Schema generation for both document forms (research R12)."""

from __future__ import annotations

import json
from typing import Any, Literal

from pydantic import BaseModel

from agentstudio_schema.models import AgentDefinition, AgentPackage

SchemaForm = Literal["definition", "package"]

JSON_SCHEMA_DIALECT = "https://json-schema.org/draft/2020-12/schema"

_MODELS: dict[str, type[BaseModel]] = {
    "definition": AgentDefinition,
    "package": AgentPackage,
}
_TITLES = {
    "definition": "Agent Studio Agent Definition (agentstudio/v1, canonical form)",
    "package": "Agent Studio Agent Package manifest (agentstudio/v1, authoring form)",
}
SCHEMA_FILES = {
    "definition": "agent-definition.v1.schema.json",
    "package": "agent-package.v1.schema.json",
}


def generate_schema(form: str) -> dict[str, Any]:
    """Return the JSON Schema for ``form`` ('definition' or 'package')."""
    if form not in _MODELS:
        raise ValueError(f"Unknown schema form: {form!r}")
    body = _MODELS[form].model_json_schema(by_alias=True, mode="validation")
    body["title"] = _TITLES[form]
    return {
        "$schema": JSON_SCHEMA_DIALECT,
        "$id": f"urn:agentstudio:schema:agent-{form}:v1",
        **body,
    }


def schema_json(form: str) -> str:
    """Serialize the schema canonically (sorted keys, 2-space indent, trailing newline)."""
    return json.dumps(generate_schema(form), sort_keys=True, indent=2, ensure_ascii=False) + "\n"
