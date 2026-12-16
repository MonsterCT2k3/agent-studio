# Data Model: Agent Definition Schema v1 (F001)

The final field-level contract is the generated JSON Schema under
`packages/agent-schema/schemas/`. This document is the design-time description it is generated from.

All objects reject unknown fields. Types are strict (no string→number or string→bool coercion;
integers are accepted where a number is expected).

## AgentDefinition (canonical) / AgentPackage manifest (authoring)

| Field | Type | Required | Rule |
|---|---|---|---|
| `apiVersion` | `"agentstudio/v1"` | yes | Any other value → `unsupported_api_version` |
| `kind` | `"Agent"` | yes | |
| `metadata` | Metadata | yes | |
| `spec` | Spec | yes | |

The two forms are identical except for `spec.instructions` (see Instructions).

## Metadata

| Field | Type | Required | Default | Rule |
|---|---|---|---|---|
| `slug` | string | yes | — | `^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$` (1–63 chars, lowercase, digits, hyphens; no leading or trailing hyphen) |
| `name` | string | yes | — | 1–100 chars |
| `description` | string | no | `""` | ≤ 1000 chars |
| `labels` | map string→string | no | `{}` | ≤ 20 entries; key `^[a-z0-9](?:[a-z0-9._/-]{0,61}[a-z0-9])?$`; value ≤ 100 chars |
| `version` | string \| null | no | `null` | ≤ 64 chars; **informational only**: it never drives platform versioning (ADR-0005) |

## Spec

| Field | Type | Required | Default | Rule |
|---|---|---|---|---|
| `execution_mode` | `autonomous` \| `workflow` \| `hybrid` | no | `autonomous` | Only `autonomous` is accepted in this version; others → `unsupported_value` |
| `model` | Model | yes | — | |
| `persona` | Persona | no | all-default Persona | |
| `instructions` | Instructions | yes | — | |
| `memory` | Memory | no | defaults below | |
| `runtime` | RuntimeLimits | no | defaults below | |

**Reserved (unsupported) sections**: `tools`, `knowledge`, `workflow`, `conversation`, `guardrails`,
`evaluation`, `observability`, `deployment`, `prompts` produce `unsupported_section`, not
`unknown_field`. Each future feature removes its section from this list.

## Model

| Field | Type | Required | Default | Rule |
|---|---|---|---|---|
| `provider` | string | yes | — | `^[a-z0-9][a-z0-9._-]{0,63}$`; free identifier (no fixed list); existence is checked from F002 on |
| `name` | string | yes | — | 1–200 chars, no whitespace; free identifier, never hardcoded anywhere |
| `temperature` | number \| null | no | `null` (= provider default) | 0 ≤ x ≤ 2 |
| `max_output_tokens` | integer \| null | no | `null` | 1 ≤ x ≤ 1,000,000 |

## Persona

| Field | Type | Default | Rule |
|---|---|---|---|
| `role` | string \| null | `null` | 1–200 chars |
| `tone` | string \| null | `null` | 1–100 chars |
| `language` | string \| null | `null` | BCP 47-like: `^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$` |
| `communication_style` | string \| null | `null` | 1–500 chars |
| `domain_expertise` | list of string | `[]` | ≤ 20 items, each 1–200 chars |
| `boundaries` | list of string | `[]` | ≤ 50 items, each 1–500 chars |

## Instructions

| Form | Allowed fields | Rule |
|---|---|---|
| Package (authoring) | exactly one of `source` or `text` | `source`: relative path to a `.md`/`.txt` file inside the package; both or neither → `invalid_combination` |
| Definition (canonical) | `text` only | 1–100,000 chars after normalization; empty or whitespace-only → `empty_value` |

Normalization reads `source`, strips a UTF-8 BOM, converts line endings to `\n`, and stores the
result as `text`. File content is otherwise kept verbatim.

## Memory

| Field | Type | Default | Rule |
|---|---|---|---|
| `short_term.enabled` | boolean | `true` | |
| `short_term.max_messages` | integer | `20` | 1–1000 |
| `long_term` | — | — | Reserved → `unsupported_section` |

## RuntimeLimits

| Field | Type | Default | Rule |
|---|---|---|---|
| `max_iterations` | integer | `10` | 1–100 |
| `timeout_seconds` | integer | `60` | 1–3600 |

## ValidationIssue

Called "Validation Error" in spec.md (Key Entities); same concept.


| Field | Type | Notes |
|---|---|---|
| `code` | string (enum) | Stable code from `contracts/error-codes.md` |
| `message` | string | Human-readable; may include a suggestion |
| `file` | string \| null | Path relative to the package root (`null` for package-level issues) |
| `path` | string | Field path in dotted form with list indices, e.g. `spec.persona.boundaries[2]`; `""` for document-level |
| `line`, `column` | integer \| null | 1-based; present for syntax errors and YAML field errors when known |

## ValidationResult

| Field | Type | Notes |
|---|---|---|
| `valid` | boolean | |
| `issues` | list of ValidationIssue | Empty when valid; ordered by file, then line, then path |
| `definition` | AgentDefinition \| null | Present only when valid |

## Processing pipeline (state flow)

```text
locate manifest → read (limits, encoding) → parse (safe, dup keys, no aliases)
  → pre-checks (root mapping, apiVersion, reserved sections)          [stop on fatal]
  → model validation (collect all issues)
  → resolve references (path safety, limits) and inline                [collect issues]
  → execution-mode support check
  → valid ⇒ canonical AgentDefinition ; invalid ⇒ issues
```

Fatal (stop early): package or manifest problems, read/encoding/parse errors, security errors, and
unsupported `apiVersion`. `contracts/error-codes.md` (column "Fatal") is the authoritative list. All other issues are collected and reported together (FR-014).
