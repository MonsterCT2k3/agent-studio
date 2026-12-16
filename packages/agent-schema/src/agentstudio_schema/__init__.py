"""Agent Studio Agent Definition schema, safe package loader and validator."""

from agentstudio_schema.api import PackageValidationError, load_package, normalize
from agentstudio_schema.issues import ErrorCode, ValidationIssue, ValidationResult
from agentstudio_schema.limits import DEFAULT_LIMITS, Limits
from agentstudio_schema.models import AgentDefinition, AgentPackage
from agentstudio_schema.normalizer import to_canonical_json
from agentstudio_schema.validator import validate_package

__version__ = "0.1.0"

__all__ = [
    "DEFAULT_LIMITS",
    "AgentDefinition",
    "AgentPackage",
    "ErrorCode",
    "Limits",
    "PackageValidationError",
    "ValidationIssue",
    "ValidationResult",
    "__version__",
    "load_package",
    "normalize",
    "to_canonical_json",
    "validate_package",
]
