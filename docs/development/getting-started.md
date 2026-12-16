# Getting Started (development)

## Prerequisites

- Linux (Ubuntu is the reference platform)
- [uv](https://docs.astral.sh/uv/) ≥ 0.12 on your `PATH`. uv downloads the pinned Python (3.13)
  automatically into your user directory, so system Python is never modified.

## Setup

```bash
uv sync --locked
```

This creates `.venv/` with the workspace packages (currently `packages/agent-schema`) and the dev
tools.

## Quality gates (same as CI)

```bash
uv run ruff check
uv run ruff format --check
uv run mypy
uv run pytest
```

CI (`.github/workflows/ci.yml`) runs exactly these on every push and pull request to `main`.

## Try the CLI

```bash
uv run agentstudio validate examples/agents/customer-support
uv run agentstudio normalize examples/agents/customer-support
```

## Repository map

| Path | Content |
|---|---|
| `packages/agent-schema/` | Agent Definition schema, loader, validator, CLI |
| `examples/agents/` | Reference Agent Packages |
| `specs/NNN-*/` | Spec Kit artifacts per feature (spec, plan, tasks, verification) |
| `docs/` | Product docs, architecture, ADRs |

## Workflow

Features follow the Spec Kit workflow described in `AGENTS.md`. Never start implementing without an
approved `spec.md` and `plan.md`.
