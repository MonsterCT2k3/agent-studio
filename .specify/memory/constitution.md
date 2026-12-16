# Agent Studio Constitution

## Core Principles

### I. Specification First

- Any feature of significant scope MUST have an approved `spec.md` (what/why, user stories,
  acceptance criteria) and an approved `plan.md` (how) before implementation starts.
- Implementation MUST NOT add behavior that the active spec does not cover. Out-of-scope ideas are
  recorded as proposals, not built.
- *Verified by:* every implementation PR links its `specs/NNN-*/` directory. Reviewers reject
  unspecified behavior.

### II. Configuration-Driven Agents on a Shared Runtime

- Agent-specific behavior (persona, instructions, tools, knowledge, flows, policies) MUST live in
  Agent Definitions, never in runtime code. There MUST be no per-agent classes or agent-specific
  branches in the runtime.
- All agents MUST run on the same runtime and reusable components. New capabilities are added as
  registered, generic components.
- *Verified by:* reference agents differ only in configuration; adding an example agent requires no
  runtime code change.

### III. Explicit, Versioned Contracts

- Agent Definitions, tool definitions, workflow definitions, HTTP APIs, and runtime events MUST have
  typed, machine-checkable contracts (Pydantic models, JSON Schema, OpenAPI).
- Contracts MUST carry a version (`apiVersion`, `/api/v1`, event schema version). Breaking changes
  MUST introduce a new version.
- Generated schemas MUST be committed, and CI MUST fail on drift.
- *Verified by:* contract tests in CI.

### IV. Security Enforced in Code (NON-NEGOTIABLE)

- Authorization, workspace isolation, tool permissions, and runtime limits MUST be enforced by
  backend code, never only by prompts.
- Identity, workspace, and permissions MUST come from the authenticated request context, never from
  LLM output.
- User input, retrieved documents, tool results, and MCP output are untrusted. They MUST NOT be placed
  in the system-instruction channel, and LLM-generated arguments MUST be schema-validated before use.
- There MUST be no `eval`/`exec`, no dynamic imports from user-controlled strings, and no execution of
  user-supplied code. Handlers are resolved only through platform registries by key.
- File handling MUST prevent path traversal and symlink escape, and MUST enforce size and type limits.
  Outbound HTTP tools MUST prevent SSRF.
- Secrets MUST come from the environment or a secret store. They MUST NOT be committed, logged, or emitted
  in events.
- *Verified by:* negative tests (cross-workspace access, traversal, invalid arguments) in each
  relevant feature, and review checklist.

### V. Human Control over Side Effects

- Tools MUST declare a side-effect class. Tools whose policy requires approval MUST NOT execute
  before an approval bound to the specific action, payload hash, user, and expiry. A changed payload
  requires new approval.
- Side-effecting operations MUST be idempotent under retry.
- Approvals, rejections, and executions MUST be auditable.
- *Verified by:* behavioral scenarios asserting "no execution before approval" and "no duplicate on
  retry".

### VI. Testable Behavior

- Every feature MUST ship with automated tests at the levels its plan identifies (unit,
  integration, contract), including error cases.
- Conversational behavior MUST be covered by behavioral scenarios that run deterministically against
  the mock LLM provider in CI. Live-model evaluations are opt-in and MUST NOT gate CI.
- Tests MUST NOT be deleted or weakened to make CI pass.
- *Verified by:* CI results. Every acceptance criterion maps to a test or recorded manual evidence in
  `verification.md`.

### VII. Observable Execution

- Every agent run MUST emit structured, ordered events (run, model, tool, retrieval, workflow,
  approval) correlated by run, conversation, and agent-version IDs.
- Events and logs MUST NOT contain secrets, raw credentials, or private model reasoning. Sensitive
  data MUST be redacted before leaving the platform.
- Debugging MUST rely on traces, not on model chain-of-thought.
- *Verified by:* event contract tests, and a run trace sufficient to explain a failed scenario.

### VIII. Provider and Framework Independence

- Domain and runtime packages MUST NOT import web frameworks, ORMs, agent frameworks, gateways, or
  provider SDKs. These live in adapters behind interfaces.
- Agent Definitions MUST NOT require runtime code changes to switch model or provider. The runtime MUST NOT hardcode model names.
- Data MUST NOT be sent to a provider other than the configured one without explicit configuration.
- *Verified by:* package dependency declarations, and import checks in CI where practical.

### IX. Immutable Published Versions

- Publishing MUST create an immutable, self-contained snapshot of the resolved Agent Definition with
  a platform-assigned version number. Published snapshots MUST NOT be edited.
- Rollback MUST change only the active-version pointer. Conversations stay pinned to their version,
  and a run never switches version mid-execution.
- *Verified by:* tests that attempt mutation of published versions and assert failure.

### X. Simplicity and Scope Control

- Choose the simplest solution that meets the current spec. Add no infrastructure, dependency, or
  abstraction without a present need stated in the plan.
- Abstractions are allowed only at boundaries that need substitution, testing, or extension.
- Changes MUST be small and reviewable and limited to the feature's scope.
- *Verified by:* the plan's Constitution Check. Any violation is justified in Complexity Tracking.

### XI. Documentation Consistency

- Code, specs, contracts, tests, and docs MUST agree when a feature is merged. Divergence from the plan
  MUST be documented in the feature's verification report.
- Significant architectural decisions MUST be recorded as ADRs before or with the change.
- *Verified by:* PR review. `/speckit-analyze` before implementation; `/speckit-converge` after.

## Technical Constraints

- Architecture: modular monolith in a single monorepo (ADR-0002). Services are extracted only for a
  demonstrated need, recorded by ADR.
- Backend baseline: Python 3.13 via uv, Pydantic v2; FastAPI, SQLAlchemy 2, Alembic once persistence
  exists (ADR-0003). Frontend: TypeScript via pnpm, stack confirmed by ADR at the first frontend feature.
- Source of truth: PostgreSQL for agents and versions. YAML/JSON packages are interchange only (ADR-0005).
  The runtime consumes only resolved Agent Definitions (ADR-0004).
- Changing the approved stack or adding a framework-level dependency requires an ADR accepted by the
  Product Owner.
- Language: code, identifiers, contracts, and ADRs in English. Product docs and Product Owner
  communication in Vietnamese.

## Development Workflow and Quality Gates

1. `/speckit-specify` → `/speckit-clarify` → **Product Owner approves spec**.
2. `/speckit-plan` (Constitution Check MUST pass or be justified) → `/speckit-checklist` →
   **Product Owner approves plan**.
3. `/speckit-tasks` → `/speckit-analyze` (no unresolved critical findings).
4. `/speckit-implement` on branch `NNN-short-name`.
5. Verify: `/speckit-converge`; run tests, lint, and type checks; write
   `specs/NNN-*/verification.md` mapping each acceptance criterion to evidence, listing limitations
   and technical debt.
6. Pull request into `main`. CI MUST be green. A task or feature MUST NOT be reported done without executed
   verification.

**Definition of Done:** functional requirements and acceptance criteria verified; relevant tests
executed and passing; error cases handled; security requirements met; docs updated; known
limitations recorded; no known serious regression; consistent with this constitution.

## Governance

- This constitution supersedes other practices and guidance files. `AGENTS.md`/`CLAUDE.md` MUST NOT
  contradict it.
- Amendments: proposed in writing with rationale, accepted by the Product Owner, applied via
  `/speckit-constitution`, and committed as `docs: amend constitution to vX.Y.Z`.
- Versioning (semantic): MAJOR for removing or redefining a principle; MINOR for a new principle or section, or
  materially expanded guidance; PATCH for clarifications and wording.
- Compliance: every plan includes a Constitution Check. Every PR review confirms compliance. Violations
  are either fixed or justified in the plan's Complexity Tracking table.

**Version**: 1.0.0 | **Ratified**: 2026-12-16 | **Last Amended**: 2026-12-16
