"""Validation issue types and the stable error-code contract.

The values of :class:`ErrorCode` are a public contract documented in
``specs/001-agent-definition-schema/contracts/error-codes.md``. Never rename a value.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from agentstudio_schema.models import AgentDefinition


class ErrorCode(StrEnum):
    PACKAGE_NOT_FOUND = "package_not_found"
    MANIFEST_NOT_FOUND = "manifest_not_found"
    MANIFEST_AMBIGUOUS = "manifest_ambiguous"
    UNSAFE_PATH = "unsafe_path"
    FILE_NOT_FOUND = "file_not_found"
    NOT_A_FILE = "not_a_file"
    FILE_TYPE_NOT_ALLOWED = "file_type_not_allowed"
    FILE_TOO_LARGE = "file_too_large"
    PACKAGE_TOO_LARGE = "package_too_large"
    TOO_MANY_FILES = "too_many_files"
    ENCODING_ERROR = "encoding_error"
    PARSE_ERROR = "parse_error"
    DUPLICATE_KEY = "duplicate_key"
    YAML_ALIAS_NOT_ALLOWED = "yaml_alias_not_allowed"
    YAML_TAG_NOT_ALLOWED = "yaml_tag_not_allowed"
    INVALID_ROOT = "invalid_root"
    UNSUPPORTED_API_VERSION = "unsupported_api_version"
    UNSUPPORTED_SECTION = "unsupported_section"
    UNSUPPORTED_VALUE = "unsupported_value"
    MISSING_FIELD = "missing_field"
    UNKNOWN_FIELD = "unknown_field"
    INVALID_TYPE = "invalid_type"
    INVALID_VALUE = "invalid_value"
    INVALID_FORMAT = "invalid_format"
    OUT_OF_RANGE = "out_of_range"
    EMPTY_VALUE = "empty_value"
    INVALID_COMBINATION = "invalid_combination"


#: Codes after which validation stops (contracts/error-codes.md, column "Fatal").
FATAL_CODES: frozenset[ErrorCode] = frozenset(
    {
        ErrorCode.PACKAGE_NOT_FOUND,
        ErrorCode.MANIFEST_NOT_FOUND,
        ErrorCode.MANIFEST_AMBIGUOUS,
        ErrorCode.UNSAFE_PATH,
        ErrorCode.FILE_TOO_LARGE,
        ErrorCode.PACKAGE_TOO_LARGE,
        ErrorCode.TOO_MANY_FILES,
        ErrorCode.ENCODING_ERROR,
        ErrorCode.PARSE_ERROR,
        ErrorCode.DUPLICATE_KEY,
        ErrorCode.YAML_ALIAS_NOT_ALLOWED,
        ErrorCode.YAML_TAG_NOT_ALLOWED,
        ErrorCode.INVALID_ROOT,
        ErrorCode.UNSUPPORTED_API_VERSION,
    }
)


@dataclass(frozen=True, slots=True)
class ValidationIssue:
    """One problem found in a package (data-model.md ValidationIssue)."""

    code: ErrorCode
    message: str
    file: str | None = None
    path: str = ""
    line: int | None = None
    column: int | None = None

    def sort_key(self) -> tuple[str, int, str, str]:
        return (self.file or "", self.line or 0, self.path, self.code.value)

    def to_dict(self) -> dict[str, Any]:
        return {
            "code": self.code.value,
            "message": self.message,
            "file": self.file,
            "path": self.path,
            "line": self.line,
            "column": self.column,
        }


@dataclass(frozen=True, slots=True)
class ValidationResult:
    """Outcome of validating a package (data-model.md ValidationResult)."""

    valid: bool
    issues: tuple[ValidationIssue, ...] = field(default_factory=tuple)
    definition: AgentDefinition | None = None
