# Implementation Plan: Agent Definition Schema & Validation

**Branch**: `001-agent-definition-schema` | **Date**: 2026-12-16 | **Spec**: [spec.md](./spec.md)

**Status**: Draft, awaiting Product Owner approval

## Summary

Deliver the first version of the central `agentstudio/v1` contract and a safe pipeline from an
**Agent Package** (authoring files) to a canonical, self-contained **Agent Definition** (ADR-0004).
Deliverables:
- a pure-Python workspace package `agentstudio-schema` with strict Pydantic models;
- a hardened YAML/JSON loader (no duplicate keys, aliases or unsafe tags; path confinement; size and type limits);
- normalization to deterministic canonical JSON;
- stable, documented error codes;
- committed JSON Schemas with a drift check;
- an argparse CLI (`validate`, `normalize`, `schema`) and a minimal `customer-support` example.

This first code feature also sets up the repository's quality baseline: a uv workspace, ruff, strict
mypy, pytest, and GitHub Actions CI.

## Technical Context

**Language/Version**: Python 3.13 (pinned via `.python-version`, provisioned by uv)

**Primary Dependencies**: runtime: `pydantic` 2.14.x, `PyYAML` 6.0.x. Dev: `pytest` 9.2, `ruff` 0.17,
`mypy` 2.5 (pydantic plugin), `jsonschema` 4.26 (test-only independent validator). See research R2–R7.

**Storage**: N/A (files in, JSON out)

**Testing**: pytest. Unit (models, loader, normalizer, error mapping), security (malicious
fixtures), contract (schema drift, CLI output and exit codes, error-code coverage), golden (normalized
example).

**Target Platform**: Linux (developer machines, CI `ubuntu-latest`)

**Project Type**: Library and CLI inside a monorepo (uv workspace)

**Performance Goals**: validate a package within limits in < 2 s end to end, including interpreter start (SC-001)

**Constraints**: no network, no code execution from input, no writes except explicit `--output`.
Limits: 1 MiB per file, 5 MiB per package, 100 files (R10).

**Scale/Scope**: one package, about 8 source modules, 2 JSON Schemas, 1 example, about 30 fixtures

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Assessment | Status |
|---|---|---|
| I Specification First | Spec approved by PO on 2026-12-16; plan pending approval | ✅ |
| II Configuration-Driven / Shared Runtime | Contract only; no agent-specific code; the example differs purely by config | ✅ |
| III Explicit, Versioned Contracts | Pydantic models with `apiVersion`; JSON Schemas committed and drift-checked in CI; error codes and CLI contract documented | ✅ |
| IV Security Enforced in Code | Path confinement, symlink-escape rejection, limits, safe YAML (no tags/aliases/dup keys), no eval/dynamic import; security fixture suite | ✅ |
| V Human Control over Side Effects | N/A (no side-effecting operations) | — |
| VI Testable Behavior | Unit, contract, security and golden tests; every error code has a fixture. Behavioral scenarios N/A (no conversation yet) | ✅ |
| VII Observable Execution | N/A (no runs). Structured issues serve diagnosability | — |
| VIII Provider & Framework Independence | Package depends only on pydantic and PyYAML; no provider or model lists; model/provider are free identifiers | ✅ |
| IX Immutable Published Versions | Prepares for it: canonical definitions are self-contained and deterministic (R11) | ✅ |
| X Simplicity & Scope Control | 2 runtime deps; stdlib argparse and difflib; one workspace package; no coverage, docs-site or pre-commit tooling yet | ✅ |
| XI Documentation Consistency | Error codes, CLI contract, quickstart; package README; development setup doc added | ✅ |

**Post-design re-check (after Phase 1)**: still passes. No violations, so Complexity Tracking is empty.

## Project Structure

### Documentation (this feature)

```text
specs/001-agent-definition-schema/
├── plan.md              # this file
├── research.md          # Phase 0: verified technology decisions
├── data-model.md        # Phase 1: schema fields, issue model, pipeline
├── quickstart.md        # Phase 1: end-to-end validation guide
├── contracts/
│   ├── cli.md           # CLI commands, exit codes, output formats
│   └── error-codes.md   # stable validation error codes
├── checklists/requirements.md
└── tasks.md             # Phase 2 (/speckit-tasks)
```

### Source Code (repository root)

```text
pyproject.toml                      # virtual uv workspace root; dev dependency group; ruff/mypy/pytest config
.python-version                     # 3.13
uv.lock
.github/workflows/ci.yml            # lint, format check, mypy, pytest
docs/development/getting-started.md # setup and quality commands

packages/agent-schema/
├── pyproject.toml                  # agentstudio-schema; uv_build; deps pydantic, pyyaml; script "agentstudio"
├── README.md                       # purpose, usage, link to contracts
├── schemas/
│   ├── agent-definition.v1.schema.json   # generated, committed
│   └── agent-package.v1.schema.json      # generated, committed
├── src/agentstudio_schema/
│   ├── __init__.py                 # public API: load_package(), validate_package(), normalize(), models
│   ├── models.py                   # Pydantic models (definition + package variants), constants
│   ├── issues.py                   # ErrorCode enum, ValidationIssue, ValidationResult
│   ├── limits.py                   # size/type/count limits, allowlists
│   ├── yaml_loader.py              # strict SafeLoader subclass + position map
│   ├── loader.py                   # manifest discovery, safe reads, path confinement, JSON/YAML parse
│   ├── validator.py                # pre-checks, Pydantic error → code mapping, suggestions
│   ├── normalizer.py               # inlining, defaults, canonical JSON serialization
│   ├── schema_export.py            # JSON Schema generation with $id/title
│   └── cli.py                      # argparse entry point
└── tests/
    ├── unit/
    ├── security/
    ├── contract/                   # schema drift, CLI contract, error-code coverage
    ├── golden/customer-support.definition.json
    └── fixtures/packages/<case>/   # one directory per error/edge case

examples/agents/customer-support/
├── agent.yaml
└── prompts/system.md
```

**Structure Decision**: per ADR-0002, a virtual uv workspace root with a single member,
`packages/agent-schema`, that has no web, DB or provider dependencies. Tests live inside the package
because they cover only this package. Repository-level `tests/` is introduced when cross-package
integration tests exist. The CLI lives in this package for now (research R14).

## Implementation approach (order)

1. **Workspace & tooling**: root `pyproject.toml`, `.python-version`, package skeleton, ruff/mypy
   (pydantic plugin with `init_typed`)/pytest config, `uv lock`, CI workflow. Verify that `uv sync`
   works with local uv 0.12.3 and the uv_build backend (R8 fallback otherwise).
2. **Issues & limits**: `ErrorCode` enum matching `contracts/error-codes.md` exactly.
3. **Models**: data-model.md, with field descriptions (they feed the JSON Schema).
4. **Strict YAML loader**: dup keys, aliases, tags, position map. Security fixtures first (test-first).
5. **Loader**: manifest discovery, path confinement, limits, encoding, JSON dup keys.
6. **Validator**: pre-checks, error mapping, suggestions, ordering, collect-all semantics.
7. **Normalizer**: inline, defaults, canonical JSON, idempotence; golden test.
8. **Schema export**: two schemas, committed; drift test; independent `jsonschema` validation of the example.
9. **CLI**: commands, formats, exit codes per `contracts/cli.md`; contract tests via subprocess.
10. **Example and docs**: `customer-support` example, package README, getting-started doc; quickstart run-through.
11. **Verify**: `/speckit-converge`, full quality gates, `verification.md` mapping FR/SC → evidence.

## Risks & mitigations

| Risk | Mitigation |
|---|---|
| Schema over-design before the runtime exists | Only fields F002 needs; reserved sections rejected explicitly; additions are additive within v1 |
| Local uv 0.12.3 vs uv_build 0.13 | Verify in step 1; fallback hatchling, or uv update with PO approval |
| Pydantic error types changing on upgrade | Our own code mapping, with a contract test asserting each fixture's code |
| TOCTOU in path checks | Accepted for local CLI; flagged for F008 server-side import (R9) |
| Strict rejection annoys authors | Clear messages with suggestions; revisit by spec amendment if needed |

## Complexity Tracking

No violations.
