# ADR-0003: Backend baseline stack

- Status: Accepted
- Date: 2026-12-16
- Deciders: Product Owner

## Context

The brief proposes Python, FastAPI, Pydantic, SQLAlchemy, Alembic, pytest and uv. The local system
Python is 3.14. The ecosystem around it (DB drivers, AI SDKs) may lag the newest Python release.

## Decision

- **Python 3.13**, pinned per project via `uv` (`.python-version`). No change to system Python.
  Re-evaluate 3.14 once all chosen dependencies publish wheels for it.
- **Pydantic v2** for typed models, validation and JSON Schema generation (F001 onward).
- **FastAPI** for HTTP/SSE (from F006), **SQLAlchemy 2 (async)** plus **Alembic** for persistence (from F006).
- **Tooling:** `pytest`, `ruff` (lint and format), and a static type checker in CI. The exact checker
  (mypy or pyright) is chosen in the F001 plan after checking current compatibility.
- Exact library versions are pinned in `uv.lock` and verified against official documentation in each feature's `research.md`.
- Deferred, each needing its own ADR when the need arises: LangGraph, LiteLLM, Celery or another queue,
  Redis, MinIO, Langfuse, DeepEval.

## Consequences

- F001 needs only Pydantic and the dev tooling, with no web or DB dependencies yet.
- Deferring the heavy frameworks keeps the core independent of them, which the dependency rules require anyway.
