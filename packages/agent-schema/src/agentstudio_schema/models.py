"""Agent Definition schema ``agentstudio/v1`` (data-model.md).

Two forms share the same structure (ADR-0004):

* :class:`AgentPackage` is the authoring manifest; ``spec.instructions`` may reference a file.
* :class:`AgentDefinition` is the canonical, self-contained form; instructions are inline text.

All models are strict (no string-to-number or string-to-bool coercion) and reject unknown fields.
Field descriptions feed the generated JSON Schemas.
"""

from __future__ import annotations

from typing import Annotated, Literal, Self

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, model_validator
from pydantic_core import PydanticCustomError

SUPPORTED_API_VERSION = "agentstudio/v1"
SUPPORTED_EXECUTION_MODES: frozenset[str] = frozenset({"autonomous"})

#: Spec sections reserved for future versions; they produce ``unsupported_section``.
RESERVED_SPEC_SECTIONS: frozenset[str] = frozenset(
    {
        "tools",
        "knowledge",
        "workflow",
        "conversation",
        "guardrails",
        "evaluation",
        "observability",
        "deployment",
        "prompts",
    }
)
#: Memory sections reserved for future versions.
RESERVED_MEMORY_SECTIONS: frozenset[str] = frozenset({"long_term"})

SLUG_PATTERN = r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$"
LABEL_KEY_PATTERN = r"^[a-z0-9](?:[a-z0-9._/-]{0,61}[a-z0-9])?$"
PROVIDER_PATTERN = r"^[a-z0-9][a-z0-9._-]{0,63}$"
MODEL_NAME_PATTERN = r"^\S+$"
LANGUAGE_PATTERN = r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$"

MAX_INSTRUCTIONS_CHARS = 100_000


def _not_blank(value: str) -> str:
    if not value.strip():
        raise PydanticCustomError("empty_value", "Value must not be empty or whitespace only")
    return value


InstructionText = Annotated[
    str,
    Field(min_length=1, max_length=MAX_INSTRUCTIONS_CHARS),
    AfterValidator(_not_blank),
]
LabelKey = Annotated[str, Field(pattern=LABEL_KEY_PATTERN)]
LabelValue = Annotated[str, Field(max_length=100)]


class _StrictModel(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)


class Metadata(_StrictModel):
    """Identity and descriptive information about the agent."""

    slug: str = Field(
        pattern=SLUG_PATTERN,
        description="Human-readable identifier, unique per workspace: lowercase letters, digits "
        "and hyphens, 1-63 chars, no leading or trailing hyphen.",
    )
    name: str = Field(min_length=1, max_length=100, description="Display name.")
    description: str = Field(default="", max_length=1000, description="Short description.")
    labels: dict[LabelKey, LabelValue] = Field(
        default_factory=dict,
        max_length=20,
        description="Free-form key/value labels for organization (max 20).",
    )
    version: str | None = Field(
        default=None,
        max_length=64,
        description="Informational author version. Never controls platform versioning, which "
        "assigns version numbers on publish.",
    )


class Model(_StrictModel):
    """Language model configuration. Provider and model are free identifiers."""

    provider: str = Field(
        pattern=PROVIDER_PATTERN,
        description="Model provider identifier (e.g. a registered provider key). Not a fixed list.",
    )
    name: str = Field(
        min_length=1,
        max_length=200,
        pattern=MODEL_NAME_PATTERN,
        description="Provider-specific model name, without whitespace.",
    )
    temperature: float | None = Field(
        default=None,
        ge=0,
        le=2,
        allow_inf_nan=False,
        description="Sampling temperature between 0 and 2; null means the provider default.",
    )
    max_output_tokens: int | None = Field(
        default=None,
        ge=1,
        le=1_000_000,
        description="Maximum tokens in one model response; null means the provider default.",
    )


class Persona(_StrictModel):
    """How the agent presents itself."""

    role: str | None = Field(
        default=None, min_length=1, max_length=200, description="Role the agent plays."
    )
    tone: str | None = Field(
        default=None, min_length=1, max_length=100, description="Tone of voice."
    )
    language: str | None = Field(
        default=None,
        pattern=LANGUAGE_PATTERN,
        description="Primary language as a BCP 47-like tag, e.g. 'vi' or 'en-US'.",
    )
    communication_style: str | None = Field(
        default=None, min_length=1, max_length=500, description="Communication style."
    )
    domain_expertise: list[Annotated[str, Field(min_length=1, max_length=200)]] = Field(
        default_factory=list, max_length=20, description="Areas of expertise (max 20)."
    )
    boundaries: list[Annotated[str, Field(min_length=1, max_length=500)]] = Field(
        default_factory=list, max_length=50, description="Behavioral boundaries (max 50)."
    )


class ShortTermMemory(_StrictModel):
    """Recent conversation history kept in context."""

    enabled: bool = Field(default=True, description="Whether recent messages are kept.")
    max_messages: int = Field(
        default=20, ge=1, le=1000, description="Maximum recent messages kept (1-1000)."
    )


class Memory(_StrictModel):
    """Memory configuration. Long-term memory is reserved for a future version."""

    short_term: ShortTermMemory = Field(
        default_factory=ShortTermMemory, description="Short-term memory settings."
    )


class RuntimeLimits(_StrictModel):
    """Execution limits enforced by the runtime."""

    max_iterations: int = Field(
        default=10, ge=1, le=100, description="Maximum reasoning/tool iterations per run (1-100)."
    )
    timeout_seconds: int = Field(
        default=60, ge=1, le=3600, description="Maximum run duration in seconds (1-3600)."
    )


class PackageInstructions(_StrictModel):
    """System instructions in authoring form: exactly one of ``source`` or ``text``."""

    source: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
        description="Relative path to a .md or .txt file inside the package.",
    )
    text: InstructionText | None = Field(default=None, description="Inline instructions text.")

    @model_validator(mode="after")
    def _exactly_one(self) -> Self:
        if (self.source is None) == (self.text is None):
            raise PydanticCustomError(
                "invalid_combination",
                "Exactly one of 'source' or 'text' must be set",
            )
        return self


class DefinitionInstructions(_StrictModel):
    """System instructions in canonical form: always inline text."""

    text: InstructionText = Field(description="System instructions text.")


ExecutionMode = Literal["autonomous", "workflow", "hybrid"]


class _SpecBase(_StrictModel):
    execution_mode: ExecutionMode = Field(
        default="autonomous",
        description="How the agent runs. Only 'autonomous' is supported in this version.",
    )
    model: Model = Field(description="Language model configuration.")
    persona: Persona = Field(default_factory=Persona, description="Agent persona.")
    memory: Memory = Field(default_factory=Memory, description="Memory configuration.")
    runtime: RuntimeLimits = Field(default_factory=RuntimeLimits, description="Runtime limits.")


class PackageSpec(_SpecBase):
    """Agent behavior specification (authoring form)."""

    instructions: PackageInstructions = Field(description="System instructions.")


class DefinitionSpec(_SpecBase):
    """Agent behavior specification (canonical form)."""

    instructions: DefinitionInstructions = Field(description="System instructions.")


class _DocumentBase(_StrictModel):
    api_version: Literal["agentstudio/v1"] = Field(
        alias="apiVersion", description="Schema version of this document."
    )
    kind: Literal["Agent"] = Field(description="Document kind.")
    metadata: Metadata = Field(description="Agent metadata.")


class AgentPackage(_DocumentBase):
    """Agent Package manifest (authoring form, may reference files)."""

    spec: PackageSpec = Field(description="Agent specification.")


class AgentDefinition(_DocumentBase):
    """Agent Definition (canonical, self-contained form consumed by the runtime)."""

    spec: DefinitionSpec = Field(description="Agent specification.")
