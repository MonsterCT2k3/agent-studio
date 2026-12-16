# Research: Agent Definition Schema & Validation (F001)

**Date**: 2026-12-16 · **Method**: versions checked on PyPI / GitHub Releases on this date; key
behaviors verified by running probes against the exact versions (Python 3.13.15 via uv).

## R1. Python version

- **Decision**: Python 3.13, pinned with `.python-version`; uv provisions it (3.13.15 downloaded
  user-level; system Python 3.14 untouched).
- **Rationale**: ADR-0003. All chosen packages publish 3.13 classifiers.
- **Alternatives**: 3.14 (system) is deferred per ADR-0003; 3.12 has a shorter remaining support window.

## R2. YAML parsing — safety, duplicate keys, positions

- **Decision**: **PyYAML 6.0.5** (MIT, LibYAML C extension available) behind a custom loader derived
  from `yaml.SafeLoader` that:
  1. raises on **duplicate mapping keys** (overriding mapping construction),
  2. raises on **anchors/aliases** (rejecting them removes alias-expansion "billion laughs" risk
     entirely; agent configs do not need them),
  3. keeps SafeLoader's refusal of non-standard tags (`!!python/...` raises `ConstructorError`),
  4. records a **path → (line, column)** map from composed nodes so that field-level errors can
     report positions.
- **Verified behavior** (probe):
  - `yaml.safe_load("a: 1\na: 2")` returns `{'a': 2}`, so duplicates are **silently overwritten** by default.
    Custom handling is required.
  - A python tag under `safe_load` raises `ConstructorError`.
  - Aliases appear as `AliasEvent` in the event stream and can be detected.
  - Node `start_mark` gives 0-based line/column; we report them 1-based.
- **Alternatives**: ruamel.yaml 0.19.1 rejects duplicate keys natively and tracks positions, but its PyPI
  status is "4 - Beta", its API surface is larger, and PyYAML plus about 40 lines covers the need.

## R3. JSON manifests

- **Decision**: stdlib `json` with `object_pairs_hook` to detect duplicate keys (verified: the hook
  receives all pairs, including duplicates). Syntax errors report line/column from `JSONDecodeError`.
  Field-level errors in JSON report the field path only, not a line.
- **Alternatives**: a third-party JSON parser with positions is rejected (an extra dependency for a minor benefit).

## R4. Schema models & validation

- **Decision**: **Pydantic 2.14.4** models with `ConfigDict(strict=True, extra="forbid")`.
- **Verified behavior**:
  - In strict mode a `float` field accepts an int (`1` becomes `1.0`), while the strings `"1"` and
    `True` are rejected for numeric fields. This is the coercion policy we want for config files.
  - Error `type` values observed: `float_type`, `int_type`, `literal_error`, `string_too_short`,
    `extra_forbidden`. These map to our stable codes (see `contracts/error-codes.md`).
  - `model_json_schema()` produces a JSON Schema document.
- **Error code mapping** is done by our code, never by exposing Pydantic messages or types as the contract.
  This keeps codes stable across Pydantic upgrades.
- **Pre-model checks** (before Pydantic): root is a mapping; `apiVersion` is supported (fail fast,
  since the version selects the schema); unsupported future sections produce `unsupported_section` (so
  they are not reported as generic `unknown_field`).

## R5. CLI framework

- **Decision**: stdlib **argparse**.
- **Rationale**: three subcommands with a few options; no runtime dependency (Constitution X).
- **Alternatives**: Typer and Click give nicer help output but add dependencies with no current need. Revisit if
  the CLI grows (F002 adds `chat`).

## R6. Type checker

- **Decision**: **mypy 2.5.0** in strict mode with the **pydantic mypy plugin**, configured with
  `init_typed = true` and `init_forbid_extra = true`.
- **Verified behavior**: without `init_typed`, `A(x="s")` for `x: int` passes mypy (no error). With
  `init_typed = true` mypy reports `arg-type`. **The setting is mandatory.**
- **Alternatives**:
  - ty 1.4.0 (Astral, stable) is very fast, but in the probe it did not resolve the ad-hoc environment
    with pydantic without extra configuration, and it has no pydantic plugin. We revisit it later.
  - pyright 1.1.414 needs Node at runtime, and its PyPI classifiers stop at 3.12.

## R7. Lint, format, test

- **Decision**: **ruff 0.17.7** (lint and format), **pytest 9.2.0**. **jsonschema 4.26.0** is a
  **dev-only** dependency used to validate the example against the exported schema with an independent
  validator (User Story 4). No coverage plugin yet (YAGNI).

## R8. Workspace & build backend

- **Decision**: a virtual uv workspace root (`pyproject.toml` with `[tool.uv.workspace]
  members = ["packages/*"]`, no root package). The member `packages/agent-schema` uses the **uv_build**
  backend (`uv_build>=0.13,<0.14`; latest 0.13.16, dual MIT/Apache-2.0). It uses a `src/` layout,
  distribution name `agentstudio-schema`, import name `agentstudio_schema`.
- **Note**: local uv is 0.12.3. The build backend is resolved from the index into an isolated
  environment, so this should work. It is verified during implementation; if it fails, the fallback is
  `hatchling` 1.33.0 (MIT) or a user-level `uv self update` (with PO approval).

## R9. Path safety

- **Decision**: For each referenced file:
  1. reject absolute paths and any path containing `..` segments *before* touching the filesystem,
  2. resolve the real path (`strict=True`) of both the package root and the target,
  3. require `target.is_relative_to(root)`, which rejects symlink escapes,
  4. require a regular file (not a directory),
  5. check the extension allowlist, then size, then read.
- **Residual risk**: a time-of-check/time-of-use race between resolve and open is accepted for a local
  CLI. Server-side import (F008) must revisit this (e.g. read from an extracted archive in a private temp dir).

## R10. Limits

- **Decision** (constants, documented in contracts):
  - max **1 MiB** per file, max **5 MiB** total bytes read per package, max **100** files read;
  - manifest names `agent.yaml` / `agent.yml` / `agent.json`;
  - referenced prompt files `.md` / `.txt`;
  - UTF-8 only (a BOM is stripped); line endings normalized to `\n` in inlined text.
- **Interpretation**: limits apply to files the loader *reads* (the manifest and its references). The
  loader never walks the whole directory, which would itself be a resource-exhaustion vector.

## R11. Canonical output (determinism)

- **Decision**: a normalized definition is serialized as JSON with sorted keys, 2-space indent, UTF-8
  (`ensure_ascii=False`), `\n` line endings and a trailing newline. All fields, including
  defaults and explicit `null`s, are materialized, so the output is self-describing. Normalizing a
  normalized definition yields identical bytes (idempotence test).

## R12. Schema documents

- **Decision**: generate **two** JSON Schema documents from the models:
  - `agent-definition.v1.schema.json`, the canonical form (FR-018);
  - `agent-package.v1.schema.json`, the authoring form, which additionally allows `instructions.source`.
    Editors need this one (User Story 4).

  Both are committed under `packages/agent-schema/schemas/`, each with an `$id` of the form
  `urn:agentstudio:schema:<name>:v1`. A contract test regenerates them and fails on any difference (FR-019).

## R13. Unknown-field suggestions

- **Decision**: stdlib `difflib.get_close_matches` against the allowed field names at that level,
  included in the error message (for example, "did you mean `temperature`?").

## R14. CLI placement

- **Decision**: the `agentstudio` console script is provided by `agentstudio-schema` for now.
- **Follow-up**: F002 decides whether the CLI moves to its own package when runtime commands (`chat`) arrive.
  This is recorded so it is not mistaken for a final design.

## R15. CI

- **Decision**: one GitHub Actions workflow on `push` and `pull_request` to `main`, running on
  `ubuntu-latest` with `actions/checkout@v7.0.1` and `astral-sh/setup-uv@v10.4.2` (latest releases on
  2026-12-16). Steps: `uv sync --locked`, `ruff check`, `ruff format --check`, `mypy`, `pytest`.
- **Note**: pinning actions to commit SHAs is a hardening step to consider once a remote repository exists.
