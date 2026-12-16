# Agent Studio — Architecture Overview

> Status: Draft v0.1 · Decisions referenced here are recorded in `docs/adr/`.
> This document describes the target architecture. Each feature's `plan.md` describes what is
> actually built and may only diverge from this document via an ADR.

## 1. Architectural drivers

1. **Configuration-driven agents.** Agents are data (Agent Definitions) and one shared runtime executes them.
2. **Controllability and safety.** Side effects are gated, permissions are enforced in code, and untrusted content is kept apart from trusted instructions.
3. **Testability.** Agent behavior must be verifiable deterministically (mock provider, scenarios).
4. **Observability.** Every run produces structured events.
5. **Evolvability for a solo developer.** Prefer a modular monolith, small increments, and minimal infrastructure.

## 2. System context

```mermaid
graph LR
  Designer[Designer / Developer] -->|Web UI| Web[apps/web]
  Client[External client] -->|REST + SSE| API
  Web -->|REST + SSE| API[apps/api]
  API --> PG[(PostgreSQL + pgvector)]
  API --> LLM[LLM providers]
  API --> Ext[External tools / mock services]
```

Later additions, each introduced only when a feature needs it: Redis, a background worker, object
storage, Langfuse, and MCP servers.

## 3. Containers & code layout (target)

```text
apps/api/            FastAPI app: HTTP/SSE, auth, application services, persistence adapters
apps/web/            Next.js app: dashboard, playground (consumes API only)
packages/agent-schema/   Agent Definition models, package loader, validator, JSON Schema (pure Python)
packages/agent-runtime/  Runtime, context builder, registries, ports (pure Python, no web/DB deps)
examples/agents/     Reference Agent Packages
examples/mock-services/  Fake business systems for tools
```

Python packages are members of one **uv workspace**. Packages are split only when a boundary is
justified (ADR-0002). `llm-gateway` starts as a module inside `agent-runtime`, and `shared-types` is
generated from OpenAPI rather than written by hand.

## 4. Layers & dependency rules

```text
Presentation (web, API routers)          ─┐
Application services (use cases)          │ depends on ↓ only
Domain & Runtime (definitions, runtime,   │
  ports/interfaces, policies)             │
Infrastructure (DB repos, provider        ┘ implements domain ports
  adapters, vector store, MCP clients)
```

- `agent-schema` and `agent-runtime` MUST NOT import FastAPI, SQLAlchemy, Redis, LangGraph, LiteLLM,
  or provider SDKs. Provider adapters live behind the `ModelProvider` port.
- Abstractions are introduced only at boundaries that need substitution, testing, or extension:
  model providers, tools, persistence of runs and state, vector search, and clock/ids for tests.
- The frontend never touches the database or holds business rules.

## 5. Core flows

### 5.1 Definition pipeline (ADR-0004)

```text
Agent Package (authoring, file refs)
   └─ Loader: safe path resolution, size/type limits, no code execution
        └─ Normalizer: inline prompts/sub-files, apply defaults
             └─ Validator: schema → cross-references → policy checks
                  └─ Agent Definition (resolved, canonical JSON)
                       ├─ stored as Draft / immutable Agent Version (ADR-0005)
                       └─ Agent Factory → executable agent
```

### 5.2 Run lifecycle (detailed in a future ADR at F009/F011)

```text
user input → load conversation (pinned version) → Context Builder → execution mode
   (autonomous loop | workflow interpreter | hybrid) ↔ model / tools / retrieval
   → events streamed (SSE) and persisted → state persisted
   → [paused: awaiting approval/input] → resume on approval/input
```

Runs execute in-process (asyncio) with persisted state. A separate worker is added only when a
feature needs it (e.g. ingestion).

## 6. Trust boundaries

| Content | Trust | Handling |
|---|---|---|
| Agent Definition (validated) | Trusted config | System instructions |
| End-user messages | Untrusted | User role, never merged into system instructions |
| Retrieved documents, tool results, MCP output | Untrusted | Delimited data blocks, never instructions |
| LLM output (incl. tool arguments) | Untrusted | Schema-validated, policy-checked before any side effect |
| Identity / workspace / permissions | Backend-authoritative | Taken from the authenticated request context only |

## 7. Data ownership (initial)

- Agents, versions and deployments are owned by the agents module. Version snapshots are JSONB with relational metadata.
- Conversations, messages, runs, events and checkpoints are owned by the conversations module.
- Each module owns its own tables. Other modules access them through that module's application services, not through direct queries.
- Tables are created per feature, never ahead of need.

## 8. Decisions

| ADR | Topic | Status |
|---|---|---|
| 0001 | Record architecture decisions | Accepted |
| 0002 | Modular monolith in a monorepo (uv + pnpm workspaces) | Accepted |
| 0003 | Backend baseline: Python 3.13, Pydantic v2, FastAPI, SQLAlchemy 2, Alembic | Accepted |
| 0004 | Agent Package vs Agent Definition, schema versioning | Accepted |
| 0005 | PostgreSQL as source of truth, import/export semantics, version identity | Accepted |

Planned ADRs, each written when its feature is planned: LLM gateway approach (F004), run execution model
and SSE (F009), event schema and trace storage (F002/F009), tenancy isolation (F007), auth (F007),
tool registry, idempotency and approval binding (F005/F011), embeddings and pgvector (F012),
workflow engine (F014), expression language (F014), frontend stack and type generation (F010).
