"""Validation pipeline: Agent Package -> ValidationResult (data-model.md "Processing pipeline").

Pydantic error types are mapped to our stable :class:`ErrorCode` values here; Pydantic types
are never exposed as the contract.
"""

from __future__ import annotations

import difflib
import types
from pathlib import Path
from typing import Any, Union, get_args, get_origin

from pydantic import BaseModel, ValidationError
from pydantic_core import ErrorDetails

from agentstudio_schema.issues import FATAL_CODES, ErrorCode, ValidationIssue, ValidationResult
from agentstudio_schema.limits import DEFAULT_LIMITS, Limits
from agentstudio_schema.loader import (
    LoadedManifest,
    LoadError,
    format_path,
    load_manifest,
    read_reference,
)
from agentstudio_schema.models import (
    RESERVED_MEMORY_SECTIONS,
    RESERVED_SPEC_SECTIONS,
    SUPPORTED_API_VERSION,
    SUPPORTED_EXECUTION_MODES,
    AgentPackage,
)
from agentstudio_schema.normalizer import build_definition

Loc = tuple[str | int, ...]

_TYPE_ERRORS = frozenset(
    {"model_type", "model_attributes_type", "dict_type", "list_type", "is_instance_of"}
)
_RANGE_ERRORS = frozenset(
    {
        "greater_than",
        "greater_than_equal",
        "less_than",
        "less_than_equal",
        "too_long",
        "too_short",
        "string_too_long",
    }
)


class _Collector:
    def __init__(self, manifest: LoadedManifest) -> None:
        self.manifest = manifest
        self.issues: list[ValidationIssue] = []

    def position(self, loc: Loc) -> tuple[int | None, int | None]:
        positions = self.manifest.positions
        for n in range(len(loc), -1, -1):
            pos = positions.get(loc[:n])
            if pos is not None:
                return pos
        return None, None

    def add(self, code: ErrorCode, message: str, loc: Loc) -> None:
        line, column = self.position(loc)
        self.issues.append(
            ValidationIssue(
                code, message, self.manifest.manifest_rel, format_path(loc), line, column
            )
        )

    def add_issue(self, issue: ValidationIssue) -> None:
        self.issues.append(issue)


def _invalid(*issues: ValidationIssue) -> ValidationResult:
    return ValidationResult(valid=False, issues=tuple(sorted(issues, key=ValidationIssue.sort_key)))


def _model_at(loc: Loc) -> type[BaseModel] | None:
    """Return the model class describing the object at ``loc`` (for field suggestions)."""
    model: type[BaseModel] = AgentPackage
    for part in loc:
        if not isinstance(part, str):
            return None
        match = next(
            (f for name, f in model.model_fields.items() if (f.alias or name) == part), None
        )
        if match is None:
            return None
        annotation = match.annotation
        if get_origin(annotation) in (Union, types.UnionType):
            annotation = next((a for a in get_args(annotation) if a is not type(None)), None)
        if not (isinstance(annotation, type) and issubclass(annotation, BaseModel)):
            return None
        model = annotation
    return model


def _unknown_field_message(loc: Loc) -> str:
    name = str(loc[-1])
    model = _model_at(loc[:-1])
    message = f"Unknown field '{name}'"
    if model is not None:
        allowed = [f.alias or n for n, f in model.model_fields.items()]
        close = difflib.get_close_matches(name, allowed, n=1)
        if close:
            message += f" (did you mean '{close[0]}'?)"
    return message


def _map_error(err: ErrorDetails) -> tuple[ErrorCode, str, Loc]:
    etype = err["type"]
    loc: Loc = tuple(p for p in err["loc"] if p != "[key]")
    msg = err["msg"]
    if etype == "missing":
        return ErrorCode.MISSING_FIELD, f"Missing required field '{loc[-1]}'", loc
    if etype == "extra_forbidden":
        return ErrorCode.UNKNOWN_FIELD, _unknown_field_message(loc), loc
    if etype in ("empty_value", "invalid_combination"):
        return ErrorCode(etype), msg, loc
    if etype == "string_too_short":
        ctx = err.get("ctx") or {}
        if ctx.get("min_length") == 1:
            return ErrorCode.EMPTY_VALUE, "Value must not be empty", loc
        return ErrorCode.OUT_OF_RANGE, msg, loc
    if etype.endswith("_type") or etype in _TYPE_ERRORS:
        return ErrorCode.INVALID_TYPE, msg, loc
    if etype in _RANGE_ERRORS:
        return ErrorCode.OUT_OF_RANGE, msg, loc
    if etype == "string_pattern_mismatch":
        return ErrorCode.INVALID_FORMAT, "Value does not match the required format", loc
    return ErrorCode.INVALID_VALUE, msg, loc


def _strip_reserved(data: dict[str, Any], out: _Collector) -> dict[str, Any]:
    """Report and remove reserved sections so they are not reported as unknown fields."""
    spec = data.get("spec")
    if not isinstance(spec, dict):
        return data
    spec = dict(spec)
    for key in sorted(k for k in spec if k in RESERVED_SPEC_SECTIONS):
        out.add(
            ErrorCode.UNSUPPORTED_SECTION,
            f"Section 'spec.{key}' is not supported in {SUPPORTED_API_VERSION}",
            ("spec", key),
        )
        del spec[key]
    memory = spec.get("memory")
    if isinstance(memory, dict):
        memory = dict(memory)
        for key in sorted(k for k in memory if k in RESERVED_MEMORY_SECTIONS):
            out.add(
                ErrorCode.UNSUPPORTED_SECTION,
                f"Section 'spec.memory.{key}' is not supported in {SUPPORTED_API_VERSION}",
                ("spec", "memory", key),
            )
            del memory[key]
        spec["memory"] = memory
    return {**data, "spec": spec}


def _raw(data: dict[str, Any], *keys: str) -> Any:
    node: Any = data
    for key in keys:
        if not isinstance(node, dict):
            return None
        node = node.get(key)
    return node


def validate_package(path: str | Path, limits: Limits = DEFAULT_LIMITS) -> ValidationResult:
    """Validate an Agent Package directory or manifest file.

    Collects all non-fatal issues in one pass; stops at the first fatal issue
    (contracts/error-codes.md). On success the result carries the canonical definition.
    """
    try:
        manifest = load_manifest(Path(path), limits)
    except LoadError as exc:
        return _invalid(exc.issue)

    out = _Collector(manifest)
    data = manifest.data
    if not isinstance(data, dict):
        out.add(ErrorCode.INVALID_ROOT, "Document root must be a mapping/object", ())
        return _invalid(*out.issues)

    api_version = data.get("apiVersion")
    if "apiVersion" in data and api_version != SUPPORTED_API_VERSION:
        out.add(
            ErrorCode.UNSUPPORTED_API_VERSION,
            f"Unsupported apiVersion {api_version!r}; supported: {SUPPORTED_API_VERSION}",
            ("apiVersion",),
        )
        return _invalid(*out.issues)

    cleaned = _strip_reserved(data, out)

    package: AgentPackage | None = None
    try:
        package = AgentPackage.model_validate(cleaned)
    except ValidationError as exc:
        for err in exc.errors():
            code, message, loc = _map_error(err)
            out.add(code, message, loc)

    execution_mode = _raw(data, "spec", "execution_mode")
    if (
        isinstance(execution_mode, str)
        and execution_mode not in SUPPORTED_EXECUTION_MODES
        and execution_mode in ("workflow", "hybrid")
    ):
        out.add(
            ErrorCode.UNSUPPORTED_VALUE,
            f"execution_mode '{execution_mode}' is not supported yet (supported: autonomous)",
            ("spec", "execution_mode"),
        )

    instructions_text: str | None = None
    source = _raw(data, "spec", "instructions", "source")
    has_text = _raw(data, "spec", "instructions", "text") is not None
    if isinstance(source, str) and source and not has_text:
        try:
            instructions_text = read_reference(
                manifest.root,
                source,
                "spec.instructions.source",
                limits.prompt_suffixes,
                manifest.budget,
            )
        except LoadError as exc:
            if exc.issue.file is None:
                # Unsafe references are never touched on disk: point at the manifest field.
                out.add(exc.issue.code, exc.issue.message, ("spec", "instructions", "source"))
            else:
                out.add_issue(exc.issue)
            if exc.issue.code in FATAL_CODES:
                return _invalid(*out.issues)
    elif package is not None and package.spec.instructions.text is not None:
        instructions_text = package.spec.instructions.text

    if out.issues or package is None or instructions_text is None:
        return _invalid(*out.issues)

    try:
        definition = build_definition(package, instructions_text)
    except ValidationError as exc:
        for err in exc.errors():
            code, message, _ = _map_error(err)
            out.add_issue(
                ValidationIssue(
                    code,
                    f"Instructions file: {message}",
                    source if isinstance(source, str) else manifest.manifest_rel,
                    "spec.instructions.source" if source else "spec.instructions.text",
                )
            )
        return _invalid(*out.issues)

    return ValidationResult(valid=True, issues=(), definition=definition)
