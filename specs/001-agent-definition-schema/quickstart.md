# Quickstart: Validate F001 end to end

## Prerequisites

- Linux, `uv` ≥ 0.12 on PATH (uv provisions Python 3.13 automatically; no system changes).
- Repository checked out at branch `001-agent-definition-schema` or later.

## Setup

```bash
uv sync --locked
```

## Scenarios

| # | Run | Expected |
|---|---|---|
| 1 | `uv run agentstudio validate examples/agents/customer-support` | `VALID …`, exit 0 |
| 2 | `uv run agentstudio validate packages/agent-schema/tests/fixtures/packages/multiple-errors --format json` | `"valid": false`, ≥ 5 issues with codes, paths and lines, exit 1 (SC-005) |
| 3 | `uv run agentstudio validate packages/agent-schema/tests/fixtures/packages/path-traversal` | single `unsafe_path` issue, no outside content printed, exit 1 |
| 4 | `uv run agentstudio normalize examples/agents/customer-support --output /tmp/cs.json` then `uv run agentstudio normalize /tmp/cs.json` | second output byte-identical to `/tmp/cs.json`; no file paths inside (US3) |
| 5 | `uv run agentstudio schema --form package` | JSON Schema with field descriptions, exit 0 |
| 6 | `uv run agentstudio validate packages/agent-schema/tests/fixtures/packages/unsupported-section` | `unsupported_section` at `spec.tools`, exit 1 |

Fixture directory names above are the ones the implementation must create. Their content is defined
in `tasks.md`.

## Quality gates (same as CI)

```bash
uv run ruff check
uv run ruff format --check
uv run mypy
uv run pytest
```

Expected: all pass. The contract test fails if the committed JSON Schemas are stale. Regenerate
them with `uv run agentstudio schema --form definition --output packages/agent-schema/schemas/agent-definition.v1.schema.json`
(and likewise for `--form package`).

## Editor support (optional)

Point a YAML editor's schema mapping at
`packages/agent-schema/schemas/agent-package.v1.schema.json` for files named `agent.yaml`.
