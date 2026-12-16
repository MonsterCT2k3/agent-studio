# ADR-0001: Record architecture decisions

- Status: Accepted
- Date: 2026-12-16
- Deciders: Product Owner, Claude Code (architect role)

## Context

Agent Studio is built incrementally with AI coding agents. Decisions made in conversation are lost
unless written down, and agents need a reliable place to learn *why* the system is shaped as it is.

## Decision

Record significant architectural decisions as Markdown files in `docs/adr/`, using a lightweight
MADR-style format:

- File name `NNNN-kebab-case-title.md`, numbered sequentially, never renumbered.
- Sections: Status, Date, Deciders, Context, Options considered, Decision, Consequences.
- Status lifecycle: `Proposed` → `Accepted` | `Rejected`; later `Deprecated` or
  `Superseded by ADR-NNNN`. Accepted ADRs are not rewritten; changes create a new ADR.
- An ADR is required when a decision: chooses or replaces a framework/infrastructure component,
  defines a cross-module contract, changes data ownership, or affects security boundaries.
- The Product Owner accepts ADRs. A feature `plan.md` references the ADRs it depends on.

## Consequences

- Positive: decisions are reviewable, discoverable by agents, and traceable over time.
- Negative: small overhead per decision; mitigated by keeping ADRs short.
