# Verification Report: F001 Agent Definition Schema & Validation

**Branch**: `001-agent-definition-schema` · **Date**: 2026-12-16 · **Result**: ✅ All FR/SC verified locally

## Quality gates (executed 2026-12-16, local, Python 3.13.15, uv 0.12.3)

| Gate | Command | Result |
|---|---|---|
| Lint | `uv run ruff check` | All checks passed |
| Format | `uv run ruff format --check` | All files formatted |
| Types | `uv run mypy` (strict + pydantic plugin) | No issues in 23 source files |
| Tests | `uv run pytest` | **139 passed** (unit 39 test functions, security 12, contract 26; parametrized → 139 cases) |
| Security grep | `grep -rnE '\b(eval\|exec\|__import__)\(\|importlib' packages/agent-schema/src` | No matches |
| CI | `.github/workflows/ci.yml` | **Not yet executed**: no remote repository exists. Runs on first push/PR |

`/speckit-converge` found 1 partial gap (public `load_package()`/`normalize()` missing although
T017/T025 were checked). It was fixed as T038, and a re-assessment found no further gaps.

## Functional requirements

| FR | Evidence |
|---|---|
| FR-001 contract fields | `unit/test_models.py` (defaults, bounds, patterns); `contract/test_schema.py` |
| FR-002 package vs definition | `unit/test_models.py::test_definition_rejects_source`; `contract/test_schema.py::test_definition_schema_rejects_source` |
| FR-003 unknown fields rejected | fixture `unknown-field`; `test_models.py::test_extra_fields_rejected_everywhere` |
| FR-004 reserved sections | fixtures `unsupported-section`, `unsupported-long-term-memory` |
| FR-005 execution mode | fixture `unsupported-value`; `test_normalizer.py::test_defaults_materialized` |
| FR-006 free provider/model ids | `models.py` patterns only; example uses `openai`, SC-006 agent uses `anthropic` |
| FR-007 version informational | field description in schema; golden keeps `version` verbatim |
| FR-008 manifest discovery | fixtures `manifest-not-found`, `manifest-ambiguous`; `test_validator.py::test_single_manifest_file_input`, `test_json_manifest_valid` |
| FR-009 path confinement | `security/test_package_safety.py` (traversal, absolute, Windows forms, symlinked file/dir/manifest) |
| FR-010 limits and file types | `test_file_too_large`, `test_manifest_too_large`, `test_package_too_large_with_lowered_limit`, `test_too_many_files_with_lowered_limit`, fixture `file-type-not-allowed`, `test_manifest_file_with_disallowed_suffix` |
| FR-011 safe parsing | fixtures `yaml-alias`, `billion-laughs`, `yaml-python-tag`, `duplicate-key-yaml`, `duplicate-key-json`; `test_json_rejects_nan` |
| FR-012 no execution | `test_python_tag_never_executes` (marker file absent); `contract/test_dependencies.py::test_no_dynamic_code_execution` |
| FR-013 issue fields | `test_validator.py::test_fixture_expectations` (code, path, file, line, column); `test_cli_validate.py::test_invalid_package_json` |
| FR-014 collect all, stop on fatal | `test_multiple_errors_reported_in_one_run`; `test_fatal_issue_stops_validation` |
| FR-015 codes documented | `contracts/error-codes.md`; `contract/test_error_code_coverage.py::test_enum_matches_contract_table`, `test_fatal_set_matches_contract_table` |
| FR-016 inlining and defaults | `unit/test_normalizer.py::test_instructions_inlined_and_no_paths`, `test_defaults_materialized`, `test_bom_and_crlf_normalized` |
| FR-017 determinism and idempotence | `test_deterministic_over_ten_runs`, `test_idempotent`, `test_canonical_format` |
| FR-018 schema document | `contract/test_schema.py` (2020-12 meta-validation, descriptions on every property) |
| FR-019 drift check | `test_committed_schema_is_up_to_date` |
| FR-020 three CLI operations | `test_cli_validate.py`, `test_cli_normalize.py`, `test_schema.py::test_cli_schema_*` |
| FR-021 exit codes 0/1/2 | `test_usage_error_exit_code`, `test_unknown_format_is_usage_error`, `test_normalize_unwritable_output_is_system_error` |
| FR-022 text and JSON output | `test_invalid_package_text`, `test_invalid_package_json` |
| FR-023 reference example | `examples/agents/customer-support/`; `test_example_customer_support_is_valid`; golden file |

## Success criteria

| SC | Evidence |
|---|---|
| SC-001 < 2 s | `validate` on the example, 5 runs including interpreter start: 0.26–0.27 s |
| SC-002 every code rejected correctly | `test_every_code_is_exercised` (27/27 codes) plus per-fixture expectations |
| SC-003 zero leaks or execution | security suite: sentinel absent from results and CLI output; marker never created |
| SC-004 determinism | 10-run test and idempotence test; quickstart S4 `cmp` byte-identical |
| SC-005 five errors in one run | fixture `multiple-errors` (5 issues), quickstart S2 |
| SC-006 author from docs only | a restaurant agent written from `README.md` and the package schema validated `VALID` on the first try (quickstart run, 2026-12-16) |
| SC-007 schema drift detected | `test_committed_schema_is_up_to_date` |

## Quickstart run (2026-12-16)

S1 VALID (exit 0) · S2 5 issues (exit 1) · S3 `unsafe_path` only, no outside content (exit 1) ·
S4 byte-identical, no paths · S5 package schema printed · S6 `unsupported_section` at `spec.tools`.

## Deviations from plan

1. **Dev dependency `types-PyYAML`** was added (mypy strict needs PyYAML stubs). jsonschema
   (test-only, untyped) uses a scoped mypy `ignore_missing_imports` override instead of another
   dependency.
2. **Ruff excludes `.specify/` and `.claude/`**: Spec Kit-managed tooling, which we do not edit.
3. **License**: Apache-2.0, decided by the PO on 2026-12-16 (PRD OQ-7 closed). Set in package metadata together with the repository `LICENSE` file.
4. **TDD order for US2**: the hardening (T021) was written together with the loader in US1, so the
   US2 security tests passed on first run instead of failing first. The tests were reviewed to
   confirm they exercise the hostile behavior (sentinel and marker assertions).
5. **New module `api.py`** (`load_package`, `normalize`, `PackageValidationError`) was added via
   convergence task T038. It was not in the plan's file list.
6. **`unsafe_path` issues point at the manifest field** (`agent.yaml:<line>`
   `spec.instructions.source`) instead of `file: null`. This complies better with FR-013, and the
   error-code contract is unchanged.
7. **Messages** for range, type and format issues reuse Pydantic's wording (e.g. "Input should be
   less than or equal to 2"). Messages are not part of the contract. `contracts/cli.md` shows an
   illustrative message.

## Known limitations and technical debt

- **TOCTOU** between path resolution and open (research R9) is accepted for the local CLI. It must
  be revisited for server-side import (F008).
- **JSON manifests** report line/column only for syntax errors. Field errors and duplicate keys in
  JSON have no line, and duplicate-key issues in JSON have an empty path.
- **CLI placement**: `agentstudio` lives in `agentstudio-schema` (R14). F002 decides whether it moves.
- **CI** has not run on GitHub yet, and its actions are pinned by version tag, not commit SHA.
- **ruff 0.17 also checks Markdown code blocks** in docs. This is harmless today, but be aware of it
  when editing docs.

## Constitution compliance

I ✅ approved spec and plan · II ✅ no agent-specific code · III ✅ versioned, committed, drift-checked
contracts · IV ✅ security suite and AST checks · V n/a · VI ✅ 139 tests · VII n/a · VIII ✅ deps limited to
pydantic and PyYAML (AST-enforced) · IX ✅ self-contained deterministic definitions · X ✅ minimal deps ·
XI ✅ this report, README, getting-started.
