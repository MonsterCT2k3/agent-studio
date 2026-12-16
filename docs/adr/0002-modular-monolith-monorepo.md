# ADR-0002: Modular monolith in a monorepo

- Status: Proposed
- Date: 2026-12-16
- Deciders: Product Owner

## Context

The platform spans a Python backend/runtime and a TypeScript frontend, built by one developer with
AI coding agents. The brief requires a modular monolith first and a monorepo.

## Options considered

1. **Microservices** are rejected: they add operational cost with no scaling need.
2. **Single Python package for everything** is simple, but nothing stops the runtime from importing web or DB code.
3. **Modular monolith with a few workspace packages** for boundaries that matter.

## Decision

- One repository. One deployable API process (`apps/api`) and one web app (`apps/web`).
- Python: a single **uv workspace** at the repo root. It starts with `packages/agent-schema`
  (F001) and adds `packages/agent-runtime` (F002) and `apps/api` (F006) as they are needed.
  The runtime and schema packages are pure Python, so the layering rules are enforced by package dependencies.
- JavaScript: a **pnpm workspace**, introduced with the first frontend feature (F010).
- Inside `apps/api`, business modules (`agents`, `conversations`, …) communicate through application
  services, not through each other's tables.
- A new workspace package needs a concrete reason (reuse, isolation, or dependency boundary), stated in the feature plan.

## Consequences

- Package boundaries make it a dependency error for the runtime to import web or DB code.
- Mixed-language tooling means CI runs two toolchains once the frontend exists.
- A service can be extracted later along module lines if a real need appears.
