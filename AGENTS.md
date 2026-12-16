# AGENTS.md — Guidance for Coding Agents

This file is the shared entry point for any AI coding agent working on Agent Studio.
Agent-specific files (e.g. `CLAUDE.md`) only add tool-specific notes and reference this file.

## What this project is

Agent Studio is a self-hosted Conversational AI Agent Development Platform. Agents are
**declarative configuration** (Agent Definitions) executed by **one shared runtime**.
Read `docs/product/vision.md` for the why and `docs/architecture/overview.md` for the how.

## Source-of-truth map (read only what your task needs)

| Need | Read |
|---|---|
| Non-negotiable rules | `.specify/memory/constitution.md` (always) |
| Product scope & requirements | `docs/product/prd.md` |
| Feature order, IDs, status | `docs/product/roadmap.md` |
| Architecture, layers, module boundaries | `docs/architecture/overview.md` |
| Why a technical decision was made | `docs/adr/` |
| Current feature: what / how / steps | `specs/<NNN-feature>/spec.md`, `plan.md`, `tasks.md` |
| Original input brief (historical, frozen) | `PROJECT_BRIEF.md` — do not treat as current spec when a newer doc covers the topic |

Do not load all documentation into context. Start from the constitution and the active feature.

## Development workflow (GitHub Spec Kit v1.5.1)

Every feature of significant scope follows:

1. `/speckit-specify` — WHAT and WHY (creates `specs/NNN-name/` and branch `NNN-name`)
2. `/speckit-clarify` — resolve ambiguities
3. `/speckit-plan` — HOW (plan, research, data-model, contracts, quickstart)
4. `/speckit-checklist` — requirements quality
5. `/speckit-tasks` — dependency-ordered tasks
6. `/speckit-analyze` — cross-artifact consistency (read-only)
7. `/speckit-implement` — execute tasks
8. Verify — `/speckit-converge`, then run tests/lint/type-check and write
   `specs/NNN-name/verification.md` mapping every acceptance criterion to evidence
9. Review — pull request into `main`

The Product Owner approves the spec and the plan before implementation starts.

## Working rules

- Implement only what the active spec and tasks cover. No unrequested features, scope changes,
  stack changes, or dependencies. Propose them instead.
- Keep changes small and reviewable; respect module boundaries; don't touch unrelated modules.
- Never hardcode secrets, API keys, or model names in runtime code.
- Never weaken security to go faster. Never delete or edit tests just to make CI pass.
- Never mark a task done without verification. Never claim tests pass without running them.
- Never assume a library/API capability you have not verified against its documentation.
- No fake implementations described as production-ready; label stubs and mocks explicitly.
- Record significant architectural decisions as ADRs (`docs/adr/`, MADR format).
- If a spec conflicts with the constitution or an ADR, stop and report it.

## Conventions

- Language: code, identifiers, contracts, commit messages, ADRs: English.
  Product documents and conversation with the Product Owner: Vietnamese.
- Commits: Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`, `test:`, `refactor:`).
- Branches: one branch per feature, `NNN-short-name`, merged into `main` via PR.
- Tooling: Python via `uv` (workspace at repo root), JS via `pnpm` (from the first frontend
  feature). Setup and quality-gate commands: `docs/development/getting-started.md`.

## Distinguish two kinds of "spec"

- **Development Specification** (`specs/`, `docs/`): instructs coding agents to build the platform.
- **Agent Definition** (`agentstudio/v1` YAML/JSON): configuration executed by the Agent Runtime.

Never mix them.
