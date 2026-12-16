# ADR-0004: Agent Package vs Agent Definition, and schema versioning

- Status: Proposed
- Date: 2026-12-16
- Deciders: Product Owner

## Context

The brief requires both:

- an authoring format with file references (`instructions.source: prompts/system.md`,
  `workflow.source: workflows/main.yaml`), and
- published versions that are immutable snapshots that "do not depend on files outside the snapshot".

A single model cannot serve both without ambiguity: does a stored definition contain a path or the
content? The brief also says the runtime must not execute handlers named by users, and the
illustrative `handler: orders.get_order_status` looks like an import path.

## Decision

Define **two explicit contracts**:

1. **Agent Package** is the authoring and interchange format, a directory (later a bundle) with
   `agent.yaml` and referenced files. It may contain relative file references.
2. **Agent Definition** is the canonical, resolved form. All file references are inlined, defaults
   are applied, and no filesystem paths remain. This is the only input the runtime and the Agent
   Factory accept, and the only form persisted as drafts and versions.

The loader converts a package into a definition in this order: safe path resolution (inside the package
root, no `..`, no symlink escape, size and type limits), parsing (YAML/JSON safe loaders only),
inlining, schema validation, cross-reference validation. Errors are structured as
`{code, path, message}`. Export performs the reverse mapping.

**Versioning:**

- Both contracts carry `apiVersion: agentstudio/v1` and `kind: Agent`.
- The schema is defined with Pydantic models, and JSON Schema is generated and committed. CI fails on drift.
- Breaking schema changes require a new `apiVersion` and a migration function. Migrations are not built until a v2 exists.
- **Identity:** `metadata.slug` is human-readable and unique per workspace. The internal `id` is assigned
  by the platform. Version numbers are assigned by the platform on publish (ADR-0005). A `version`
  field written in the package is informational only and never controls versioning.
- **Handler references** (tools, later custom nodes) are **registry keys** resolved against
  registries populated by platform code. They are never import paths and never resolved dynamically.

## Consequences

- Published versions are self-contained by construction.
- The runtime has no filesystem dependency, so testing and storage are simpler.
- There are two models to maintain, mitigated by deriving the package model from the definition where possible.
- Round-trip export may not reproduce the original file layout byte for byte. Only semantic equivalence is guaranteed.
