# ADR-0005: PostgreSQL as source of truth; import/export and version semantics

- Status: Proposed
- Date: 2026-12-16
- Deciders: Product Owner

## Context

Agents can be authored through YAML, the UI, and the API. If both files and the database were
writable sources, they would conflict. Published versions must be immutable and support rollback.
Conversations must keep consistent behavior.

## Decision

- In a running platform, **PostgreSQL is the single source of truth** for agents, drafts and versions.
  Files are an interchange format only.
- **Import** always creates a **new draft**. It never overwrites a draft silently and never modifies a published version.
- **Export** is one-way, from the database to an Agent Package.
- There is no automatic two-way sync between Git and the database in the MVP. GitOps comes later.
- **Publish** validates the draft and stores an **immutable Agent Version**: the canonical Agent
  Definition JSON (JSONB), a content hash, a platform-assigned monotonically increasing
  `version_number` per agent, and the author and timestamp.
- **Rollback** moves the agent's active-version pointer to an earlier version. Snapshots are never edited.
- **Conversations are pinned** to the version active when they started. A rollback or new publish
  affects only new conversations. A run never switches version mid-execution.
- **Immutability scope:** configuration is immutable, while referenced *data* (knowledge base
  documents, long-term memory) is live. If a version references workspace-level resources such as
  tools, the snapshot pins their versions. The exact mechanism is decided in the F005/F008 plans.
- Before the database exists (M1), the CLI works directly on packages. The runtime is unaffected
  because it consumes Agent Definitions only (ADR-0004).

## Consequences

- There is no source-of-truth conflict, and the Git workflow is "export → commit → import".
- Snapshots duplicate data across versions, which is acceptable at the expected scale.
- Data-level drift (a knowledge base changing under a published version) is accepted and documented, not prevented.
