---
description: "Task list for F001 Agent Definition Schema & Validation"
---

# Tasks: Agent Definition Schema & Validation

**Input**: Design documents from `specs/001-agent-definition-schema/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: REQUIRED. Constitution VI and spec SC-002/SC-003/SC-004/SC-007 demand automated tests.
Write each story's tests first and confirm they fail before implementing.

**Organization**: grouped by user story (spec.md US1–US4) so each is independently testable.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: parallelizable (different files, no dependency on incomplete tasks)
- **[Story]**: US1…US4 from spec.md

## Path Conventions

- `PKG` = `packages/agent-schema`
- `SRC` = `packages/agent-schema/src/agentstudio_schema`
- `TESTS` = `packages/agent-schema/tests`
- `FIX` = `packages/agent-schema/tests/fixtures/packages`

Fixtures that cannot live in git safely or portably (symlinks, oversized files, non-UTF-8 bytes) are
**generated at test time** in `tmp_path`.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: workspace, tooling, CI (plan step 1; research R1, R6–R8, R15)

- [X] T001 Create root `pyproject.toml` as a virtual uv workspace (`members = ["packages/*"]`), a `dev` dependency group (pytest 9.2, ruff 0.17, mypy 2.5, jsonschema 4.26), and config for ruff (lint + format, target py313), mypy (strict, `plugins = ["pydantic.mypy"]`, `[tool.pydantic-mypy] init_typed = true, init_forbid_extra = true`) and pytest (`testpaths`); create `.python-version` containing `3.13`
- [X] T002 Create `PKG/pyproject.toml` (name `agentstudio-schema`, build backend `uv_build>=0.13,<0.14`, deps `pydantic>=2.14,<3` and `pyyaml>=6.0.5,<7`, console script `agentstudio = "agentstudio_schema.cli:main"`), `SRC/__init__.py` exposing `__version__`, and `SRC/py.typed`
- [X] T003 Run `uv lock` and `uv sync --locked`, and verify that `uv_build` works with local uv 0.12.3 (research R8). If it fails, switch `PKG/pyproject.toml` to hatchling and record the deviation in `research.md`. Commit `uv.lock`
- [X] T004 [P] Create `.github/workflows/ci.yml` (on push and pull_request to `main`; `ubuntu-latest`; `actions/checkout@v7.0.1`; `astral-sh/setup-uv@v10.4.2`; steps `uv sync --locked`, `uv run ruff check`, `uv run ruff format --check`, `uv run mypy`, `uv run pytest`)
- [X] T005 Run all four quality gates on the skeleton and confirm they execute (pytest may report "no tests"); fix configuration in root `pyproject.toml` until clean

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: shared types every story uses

- [X] T006 [P] Implement `ErrorCode` (string enum, values exactly as in `contracts/error-codes.md`), `ValidationIssue` (data-model.md ValidationIssue.code, .message, .file, .path, .line, .column) and `ValidationResult` (data-model.md ValidationResult.valid, .issues, .definition) in `SRC/issues.py`, including a deterministic sort key (file, line, path)
- [X] T007 [P] Implement `Limits` (frozen dataclass: max_file_bytes 1 MiB, max_package_bytes 5 MiB, max_files 100, manifest names, manifest and prompt extension allowlists; research R10) in `SRC/limits.py`. Loader functions accept a `Limits` argument so tests can lower them, which is needed because v1 reads at most 2 files
- [X] T008 Implement strict Pydantic models in `SRC/models.py` (`ConfigDict(strict=True, extra="forbid")`; every field has a `description`): AgentDefinition/AgentPackage (data-model.md AgentDefinition.apiVersion, .kind, .metadata, .spec); Metadata (data-model.md Metadata.slug, .name, .description, .labels, .version); Spec (data-model.md Spec.execution_mode, .model, .persona, .instructions, .memory, .runtime); Model (data-model.md Model.provider, .name, .temperature, .max_output_tokens); Persona (data-model.md Persona.role, .tone, .language, .communication_style, .domain_expertise, .boundaries); Instructions in both forms (data-model.md Instructions.source, Instructions.text; package form requires exactly one, definition form allows `text` only); Memory (data-model.md Memory.short_term.enabled, .short_term.max_messages); RuntimeLimits (data-model.md RuntimeLimits.max_iterations, .timeout_seconds); constants `SUPPORTED_API_VERSION` and `RESERVED_SECTIONS` (data-model.md Spec reserved sections and Memory.long_term)
- [X] T009 [P] Write model unit tests in `TESTS/unit/test_models.py`: defaults materialize, strict typing (int accepted for float; `"1"` and `true` rejected for numbers), each pattern and bound accepts and rejects boundary values, extra fields rejected, instructions exactly-one rule
- [X] T010 [P] Create shared test helpers in `TESTS/conftest.py`: `FIX` path fixture, `make_package(tmp_path, files: dict)` builder, `run_cli(*args)` subprocess helper returning (exit_code, stdout, stderr)

**Checkpoint**: models are tested; stories can start

---

## Phase 3: User Story 1 — Validate a package with actionable errors (P1) 🎯 MVP

**Goal**: `agentstudio validate` reports valid, or reports all issues with code, file, path and line (FR-001…FR-008, FR-013…FR-015, FR-020…FR-023)

**Independent Test**: the example validates (exit 0); every US1 fixture yields its expected codes and paths (exit 1)

### Tests for User Story 1 (write first, must fail)

- [X] T011 [P] [US1] Create static fixtures in `FIX/`, one directory each with `agent.yaml` (and `prompts/system.md` where needed), plus `expected.json` listing the expected `{code, path, file, line?}`: `valid-minimal`, `missing-field`, `unknown-field` (typo `temprature` to assert the suggestion), `invalid-type`, `out-of-range`, `invalid-format` (bad slug), `invalid-value` (kind `Bot`), `empty-value` (whitespace-only instructions file), `invalid-combination` (both `source` and `text`), `unsupported-api-version`, `unsupported-section` (`spec.tools`), `unsupported-long-term-memory`, `unsupported-value` (`execution_mode: hybrid`), `invalid-root` (a YAML list), `parse-error-yaml`, `parse-error-json` (`agent.json`), `duplicate-key-yaml`, `duplicate-key-json`, `manifest-not-found`, `manifest-ambiguous`, `file-not-found`, `not-a-file` (source points to a directory), `empty-manifest` (empty `agent.yaml` → `invalid_root`), `multiple-errors` (5 independent issues; SC-005)
- [X] T012 [P] [US1] Write a parametrized test in `TESTS/unit/test_validator.py` driven by each fixture's `expected.json`: exact codes and paths, YAML line numbers, collect-all behavior (fatal codes stop early, others accumulate), deterministic issue ordering, `valid-minimal` → valid. Also add an `encoding-error` case generated at test time (Latin-1 bytes)
- [X] T013 [P] [US1] Write a CLI contract test for `validate` in `TESTS/contract/test_cli_validate.py` per `contracts/cli.md`: exit codes 0/1/2, text output format, JSON output shape (`valid`, `path`, `issues[]` fields), stdout carries only the result, accepts both directory and single-file paths

### Implementation for User Story 1

- [X] T014 [US1] Implement the strict YAML loader in `SRC/yaml_loader.py` (research R2): `SafeLoader` subclass raising on duplicate keys, anchors/aliases and non-standard tags, with distinct internal exceptions mapped to `duplicate_key`, `yaml_alias_not_allowed`, `yaml_tag_not_allowed`, `parse_error`; returns `(data, positions)` where positions maps a field path to (line, column), 1-based
- [X] T015 [US1] Implement package discovery and reading in `SRC/loader.py`: resolve the input as a directory (exactly one manifest per `Limits` names → `manifest_not_found` / `manifest_ambiguous`) or a single manifest file (root = its parent); check the manifest extension; read UTF-8 strictly (strip BOM; `encoding_error`); parse JSON with a duplicate-detecting `object_pairs_hook` (research R3) or YAML via T014; return the raw document, positions and manifest path. `package_not_found` for a missing path
- [X] T016 [US1] Implement the validation pipeline in `SRC/validator.py` (data-model.md "Processing pipeline"):
  - pre-checks: `invalid_root`; `apiVersion` presence and support (`unsupported_api_version`, fatal); reserved sections → `unsupported_section`;
  - model validation against the package model, mapping Pydantic error types to codes (`missing`→`missing_field`, `extra_forbidden`→`unknown_field` plus a `difflib` suggestion, `*_type`→`invalid_type`, bounds/length→`out_of_range`, `string_too_short` on min_length 1→`empty_value`, `string_pattern_mismatch`→`invalid_format`, `literal_error`/enum→`invalid_value`, custom exactly-one→`invalid_combination`);
  - instructions reference resolution: `file_not_found`, `not_a_file`, `file_type_not_allowed`, empty content → `empty_value`;
  - execution-mode support (`unsupported_value`);
  - attach file and line/column; sort issues; return a `ValidationResult`. Never expose raw Pydantic messages as codes
- [X] T017 [US1] Implement `SRC/cli.py` with argparse (`validate <path> [--format text|json]`, `--version`), exit codes 0/1/2, text and JSON renderers exactly per `contracts/cli.md`; expose `validate_package()` and `load_package()` in `SRC/__init__.py`
- [X] T018 [US1] Create the reference example `examples/agents/customer-support/agent.yaml` (autonomous mode, persona in Vietnamese, `instructions.source: prompts/system.md`, explicit memory and runtime values) and `examples/agents/customer-support/prompts/system.md` (FR-023); add a test in `TESTS/unit/test_validator.py` asserting it is valid

**Checkpoint**: US1 complete. Quickstart scenarios 1, 2 and 6 pass

---

## Phase 4: User Story 2 — Packages cannot escape or execute (P2)

**Goal**: path confinement, limits, and safe parsing proven by hostile fixtures (FR-009…FR-012, SC-003)

**Independent Test**: the security suite passes; a sentinel secret placed outside the package never appears in any result or CLI output; no marker file is ever created by YAML tags

### Tests for User Story 2 (write first, must fail)

- [X] T019 [P] [US2] Create static hostile fixtures in `FIX/`, each with `expected.json`: `path-traversal` (`source: ../secret.md`), `absolute-path` (`source: /etc/hostname`), `file-type-not-allowed` (`source: prompts/system.py`), `yaml-alias` (anchor and alias), `yaml-python-tag` (`!!python/object/apply:os.system` writing a marker file), `billion-laughs` (nested aliases)
- [X] T020 [P] [US2] Write `TESTS/security/test_package_safety.py`: all T019 fixtures, plus generated cases in `tmp_path`: symlink inside the package pointing outside (`unsafe_path`); symlinked manifest pointing outside; `file_too_large` (instructions file of 1 MiB + 1 byte); `package_too_large` and `too_many_files` (default limits are unreachable in v1, so pass a lowered `Limits`). For every case assert: the expected code, the sentinel string absent from the result and from CLI stdout/stderr, and the marker file absent

### Implementation for User Story 2

- [X] T021 [US2] Harden reference resolution in `SRC/loader.py` per research R9:
  - reject absolute and `..` paths lexically before any filesystem access;
  - resolve real paths with `strict=True` and require `is_relative_to(root)`;
  - require a regular file;
  - check the extension allowlist, then per-file size before reading;
  - track cumulative bytes and file count against `Limits`.

  Also ensure the manifest itself obeys the size limit and is not a symlink escaping the package root
- [X] T022 [US2] Ensure the security codes in `SRC/validator.py` are fatal where `contracts/error-codes.md` says so, and that issue messages never echo file contents (only paths relative to the package root)

**Checkpoint**: US1 + US2 complete. Quickstart scenario 3 passes

---

## Phase 5: User Story 3 — Normalize to a canonical definition (P3)

**Goal**: deterministic, self-contained Agent Definition JSON (FR-016, FR-017, SC-004)

**Independent Test**: normalizing the example equals the golden file; a second normalization is byte-identical; normalizing the output again is a no-op

### Tests for User Story 3 (write first, must fail)

- [X] T023 [P] [US3] Write `TESTS/unit/test_normalizer.py`: instructions inlined and no `source` or file path anywhere in the output; defaults materialized (data-model.md defaults); BOM stripped and CRLF→LF in inlined text; 10 runs produce identical bytes; normalizing the normalized output yields identical bytes; invalid package → no definition; output equals `TESTS/golden/customer-support.definition.json`
- [X] T024 [P] [US3] Write `TESTS/contract/test_cli_normalize.py`: valid → canonical JSON on stdout or `--output`, exit 0; invalid → nothing on stdout, no output file created, issues on stderr, exit 1

### Implementation for User Story 3

- [X] T025 [US3] Implement `SRC/normalizer.py`: convert a validated package model and resolved instructions text into an `AgentDefinition` (definition form), then serialize canonically per research R11 (sorted keys, indent 2, `ensure_ascii=False`, `\n`, trailing newline, all fields including nulls); expose `normalize()` in `SRC/__init__.py`
- [X] T026 [US3] Add the `normalize <path> [--output FILE]` command to `SRC/cli.py` per `contracts/cli.md`; write the output file only after successful validation
- [X] T027 [US3] Generate `TESTS/golden/customer-support.definition.json` from the example, **review it manually** for correctness (no paths, expected defaults), then commit it

**Checkpoint**: US1–US3 complete. Quickstart scenario 4 passes

---

## Phase 6: User Story 4 — Machine-readable schema (P4)

**Goal**: committed JSON Schemas for both forms, kept in sync (FR-018, FR-019, SC-006, SC-007)

**Independent Test**: the drift test passes; an independent validator accepts the example against the package schema and the golden file against the definition schema

### Tests for User Story 4 (write first, must fail)

- [X] T028 [P] [US4] Write `TESTS/contract/test_schema.py`: regenerated schemas equal the committed files byte for byte (drift check); every object property has a non-empty `description`; `jsonschema` (Draft 2020-12) validates the example manifest against the package schema and the golden file against the definition schema; the `unknown-field` fixture is rejected by the schema too

### Implementation for User Story 4

- [X] T029 [US4] Implement `SRC/schema_export.py`: generate schemas for the `definition` and `package` forms from the models, add `$schema` (2020-12), `$id` (`urn:agentstudio:schema:agent-definition:v1` / `urn:agentstudio:schema:agent-package:v1`) and a title; serialize canonically (sorted keys, indent 2, trailing newline)
- [X] T030 [US4] Add `schema [--form definition|package] [--output FILE]` to `SRC/cli.py` per `contracts/cli.md`
- [X] T031 [US4] Generate and commit `PKG/schemas/agent-definition.v1.schema.json` and `PKG/schemas/agent-package.v1.schema.json`

**Checkpoint**: all stories complete. Quickstart scenario 5 passes

---

## Phase 7: Polish & Cross-Cutting Concerns

- [X] T032 Write `TESTS/contract/test_error_code_coverage.py`: every `ErrorCode` member appears in at least one fixture's `expected.json` or generated security case (SC-002), and the enum matches the table in `specs/001-agent-definition-schema/contracts/error-codes.md` exactly (parse the markdown table)
- [X] T033 [P] Write `PKG/README.md`: purpose, CLI usage, limits, link to the error-code and CLI contracts, how to regenerate schemas
- [X] T034 [P] Write `docs/development/getting-started.md`: prerequisites (uv), `uv sync --locked`, quality gate commands, where the specs live; link it from `AGENTS.md` ("Conventions" section)
- [X] T035 Run every scenario in `specs/001-agent-definition-schema/quickstart.md` manually and record the results; measure `validate` wall time on the example 5 times (SC-001: < 2 s); verify SC-006 by authoring a second, different minimal agent in a temp directory using only `PKG/README.md` and the package schema, then validating it
- [X] T036 Run all quality gates (`ruff check`, `ruff format --check`, `mypy`, `pytest`) and require them all green; confirm no `eval`/`exec`/`importlib`/`__import__` usage in `SRC/` (grep); add `TESTS/contract/test_dependencies.py` asserting every module in `SRC/` imports only the standard library, `pydantic`, `yaml` or `agentstudio_schema` (Constitution VIII), parsed with `ast`
- [X] T037 Run `/speckit-converge`, then write `specs/001-agent-definition-schema/verification.md` mapping every FR-001…FR-023 and SC-001…SC-007 to evidence (test names or quickstart results), plus deviations from the plan, limitations and technical debt; update F001 status in `docs/product/roadmap.md`

---

## Dependencies & Execution Order

- **Setup (T001–T005)** blocks everything. T004 is parallel to T002–T003.
- **Foundational (T006–T010)** depends on Setup. T006, T007, T009 and T010 are parallel; T008 depends on T006 and T007; T009 tests T008.
- **US1 (T011–T018)** depends on Foundational. It is the MVP slice.
- **US2 (T019–T022)** depends on the US1 loader and validator (T014–T016). It extends them rather than standing alone.
- **US3 (T023–T027)** depends on US1 (validated models). It is independent of US2 functionally, but should run after it so normalization only ever sees hardened input.
- **US4 (T028–T031)** depends only on Foundational models (T008) and the example (T018). It can run in parallel with US2 and US3.
- **Polish (T032–T037)** depends on all stories.

```text
Setup → Foundational → US1 ─┬─> US2 ─> US3 ─┐
                            └─> US4 ────────┴─> Polish
```

## Parallel Examples

- Foundational: T006 ∥ T007 ∥ T010, then T008, then T009.
- US1 tests: T011 ∥ T012 ∥ T013 (fixtures and test code in separate files).
- After US1: the US2 track (T019→T022) ∥ the US4 track (T028→T031).
- Polish docs: T033 ∥ T034.

## Implementation Strategy

1. **MVP = Setup + Foundational + US1**: validation with good errors is already useful and demoable
   (quickstart 1, 2, 6). Commit at the checkpoint.
2. Add **US2** (security hardening) before any other consumer exists. Checkpoint commit.
3. Add **US3** (normalization). This unblocks F002. Checkpoint commit.
4. Add **US4** (schemas and drift check). Checkpoint commit.
5. **Polish and Verify**, then open a PR into `main`.

Commit at each checkpoint with Conventional Commit messages; never mark a task `[x]` without having run its tests.

---

## Phase 8: Convergence

- [X] T038 Expose `load_package(path, limits) -> AgentDefinition` and `normalize(path, limits) -> str` in `SRC/__init__.py` (raising a typed error that carries the `ValidationResult` when invalid), with unit tests in `TESTS/unit/test_public_api.py`, per T017/T025 (partial)
