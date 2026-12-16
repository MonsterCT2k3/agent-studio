"""Convenience library API on top of :func:`validate_package`."""

from __future__ import annotations

from pathlib import Path

from agentstudio_schema.issues import ValidationResult
from agentstudio_schema.limits import DEFAULT_LIMITS, Limits
from agentstudio_schema.models import AgentDefinition
from agentstudio_schema.normalizer import to_canonical_json
from agentstudio_schema.validator import validate_package


class PackageValidationError(Exception):
    """Raised when a package is invalid; carries the full :class:`ValidationResult`."""

    def __init__(self, result: ValidationResult) -> None:
        self.result = result
        summary = "; ".join(f"{i.path or '-'}: {i.code.value}" for i in result.issues)
        super().__init__(f"Invalid agent package ({len(result.issues)} issues): {summary}")


def load_package(path: str | Path, limits: Limits = DEFAULT_LIMITS) -> AgentDefinition:
    """Validate a package and return its canonical Agent Definition.

    Raises :class:`PackageValidationError` if the package is invalid.
    """
    result = validate_package(path, limits)
    if not result.valid or result.definition is None:
        raise PackageValidationError(result)
    return result.definition


def normalize(path: str | Path, limits: Limits = DEFAULT_LIMITS) -> str:
    """Validate a package and return its canonical Agent Definition JSON.

    Raises :class:`PackageValidationError` if the package is invalid.
    """
    return to_canonical_json(load_package(path, limits))
