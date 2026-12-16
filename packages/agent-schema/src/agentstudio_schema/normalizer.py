"""Normalization to the canonical, self-contained Agent Definition (research R11)."""

from __future__ import annotations

import json
from typing import Any

from agentstudio_schema.models import AgentDefinition, AgentPackage


def build_definition(package: AgentPackage, instructions_text: str) -> AgentDefinition:
    """Inline resolved instructions and return the canonical definition.

    Raises ``pydantic.ValidationError`` if the inlined text violates the definition schema.
    """
    data: dict[str, Any] = package.model_dump(by_alias=True, mode="json")
    data["spec"]["instructions"] = {"text": instructions_text}
    return AgentDefinition.model_validate(data)


def to_canonical_json(definition: AgentDefinition) -> str:
    """Serialize deterministically: sorted keys, 2-space indent, UTF-8, trailing newline."""
    data = definition.model_dump(by_alias=True, mode="json")
    return json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + "\n"
