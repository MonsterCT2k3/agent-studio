# Agent Studio — Roadmap

> Trạng thái: Draft v0.1 · Cập nhật mỗi khi một feature đổi trạng thái.
> Roadmap tổ chức theo **milestone**, mỗi milestone gồm các feature tạo ra vertical slice chạy và kiểm thử được.
> Cột "Phase gốc" ánh xạ về `PROJECT_BRIEF.md` §20 để tiện đối chiếu.

**Trạng thái feature:** `planned` → `specifying` → `planning` → `implementing` → `verifying` → `done`

## Tổng quan milestones

| Milestone | Mục tiêu | Phase gốc | Features |
|---|---|---|---|
| **M0** Foundation | Tài liệu sản phẩm, constitution, Spec Kit, hướng dẫn cho coding agent | Phase 0 | — |
| **M1** Agent Core (CLI) | Load Agent từ YAML và hội thoại qua CLI, có tools, kiểm thử bằng scenario | Phase 2 (+ tooling của Phase 1) | F001–F005 |
| **M2** Platform & API | Tạo, publish và chat với Agent qua API + web playground | Phase 1 (DB/Docker) + Phase 3 | F006–F010 |
| **M3** Tools, Approval, Knowledge | Customer Support Agent có RAG và tool kèm approval | Phase 4 (một phần) | F011–F013 |
| **M4** Conversational Design → **MVP** | Quy trình nghiệp vụ nhiều lượt bằng workflow, slot và policy (hybrid) | Phase 5 | F014–F017 |
| Post-MVP | MCP, long-term memory, visual builder, multi-agent, eval nâng cao, observability, deployment, voice | Phase 6–8 | Phân rã sau |

## Danh sách feature

| ID | Feature | Milestone | Phụ thuộc | Trạng thái |
|---|---|---|---|---|
| F001 | Agent Definition Schema & Validation | M1 | — | verifying (PR review) |
| F002 | Runtime Core + Mock Provider | M1 | F001 | planned |
| F003 | Behavioral Scenario Harness | M1 | F002 | planned |
| F004 | Real LLM Provider | M1 | F002 | planned |
| F005 | Tool Calling Core | M1 | F002 | planned |
| F006 | API & Persistence Foundation | M2 | F001 | planned |
| F007 | Auth & Workspaces | M2 | F006 | planned |
| F008 | Agent Management & Versioning | M2 | F001, F006, F007 | planned |
| F009 | Conversations, Runs & Streaming | M2 | F002, F008 | planned |
| F010 | Web Foundation & Playground | M2 | F009 | planned |
| F011 | Tool Approval (Human-in-the-Loop) | M3 | F005, F009 | planned |
| F012 | Knowledge Base & Basic RAG | M3 | F004, F009 | planned |
| F013 | Short-term Memory & Token Budgeting | M3 | F009 | planned |
| F014 | Workflow Engine Core | M4 | F005, F009 | planned |
| F015 | Intents, Entities & Slot Filling | M4 | F014 | planned |
| F016 | Hybrid Mode & Customer Support Reference Agent | M4 | F011, F012, F014, F015 | planned |
| F017 | Second Reference Agent (Restaurant, tối giản) | M4 | F016 | planned |

## Sơ đồ dependency

```mermaid
graph LR
  F001 --> F002
  F002 --> F003
  F002 --> F004
  F002 --> F005
  F001 --> F006
  F006 --> F007
  F001 --> F008
  F006 --> F008
  F007 --> F008
  F002 --> F009
  F008 --> F009
  F009 --> F010
  F005 --> F011
  F009 --> F011
  F004 --> F012
  F009 --> F012
  F009 --> F013
  F005 --> F014
  F009 --> F014
  F014 --> F015
  F011 --> F016
  F012 --> F016
  F014 --> F016
  F015 --> F016
  F016 --> F017
```

Những feature có thể làm song song: F003/F004/F005 (sau F002); F006 có thể bắt đầu ngay sau F001, song song với M1.

## Chi tiết feature

### F001 — Agent Definition Schema & Validation

- **Mục tiêu:** Định nghĩa contract trung tâm `agentstudio/v1` và đường đi an toàn từ Agent Package đến Agent Definition.
- **Phạm vi:** Pydantic models (subset dùng cho M1); package loader an toàn; normalize/inline; structured errors; export JSON Schema; CLI `validate | normalize | schema`; example package tối giản; tooling tối thiểu (uv workspace, pytest, ruff, type checker, CI).
- **Ngoài phạm vi:** Runtime, LLM, DB, API, UI, workflow/intents/slots/knowledge (chỉ chừa chỗ hoặc từ chối rõ ràng), migration thật.
- **Deliverables:** package `agent-schema`, CLI, JSON Schema được commit, `examples/agents/customer-support` (tối giản), CI workflow.
- **Acceptance criteria:** example hợp lệ normalize ra kết quả ổn định (golden); mỗi loại lỗi có mã và path đúng; path traversal và symlink bị chặn; CI fail khi JSON Schema drift; không có dynamic import/eval.

### F002 — Runtime Core + Mock Provider

- **Mục tiêu:** Một runtime dùng chung chạy hội thoại nhiều lượt từ Agent Definition.
- **Phạm vi:** `ModelProvider` port, scripted mock provider, model provider registry, Agent Factory, conversation trong bộ nhớ, Context Builder cơ bản (instructions + persona + sliding window, phân tách trust), runtime events, giới hạn runtime, CLI `chat`.
- **Acceptance criteria:** hai Agent Definition khác nhau chạy trên cùng runtime; event sequence đúng contract; giới hạn được tôn trọng.

### F003 — Behavioral Scenario Harness

- **Mục tiêu:** Kiểm thử hành vi hội thoại tự động ngay từ đầu.
- **Phạm vi:** format scenario YAML (turns, assertions trên response/events/tool calls), runner tích hợp pytest, chạy trong CI với mock provider.
- **Acceptance criteria:** scenario pass/fail đúng; báo lỗi chỉ rõ turn và assertion thất bại.

### F004 — Real LLM Provider

- **Mục tiêu:** Kết nối một provider thật phía sau port, không đổi runtime.
- **Phạm vi:** adapter (lựa chọn qua ADR), streaming, token usage, chuẩn hóa lỗi, timeout/retry, live tests opt-in.
- **Acceptance criteria:** cùng Agent chạy được với mock và provider thật chỉ bằng cấu hình; key không bị log.

### F005 — Tool Calling Core

- **Mục tiêu:** Agent gọi registered tools an toàn (autonomous loop).
- **Phạm vi:** Tool Definition schema, Tool Registry theo key, validate arguments, side-effect classification, tool events, `max_iterations`, mock tools cho example.
- **Acceptance criteria:** tham chiếu tool không tồn tại bị từ chối lúc validate; arguments sai không đến được handler; vòng lặp bị chặn ở giới hạn.

### F006 — API & Persistence Foundation

- **Phạm vi:** FastAPI app, config theo environment, Postgres qua Docker Compose, SQLAlchemy + Alembic, health check, standard error format, OpenAPI, structured logging, integration tests trong CI.

### F007 — Auth & Workspaces

- **Phạm vi:** đăng ký/đăng nhập cơ bản, session, workspace, membership, roles rút gọn, workspace scoping trên mọi truy vấn, test chống truy cập chéo.

### F008 — Agent Management & Versioning

- **Phạm vi:** Agent CRUD, import → draft, validate, publish snapshot bất biến (JSONB), version history, rollback qua active version pointer, export.

### F009 — Conversations, Runs & Streaming

- **Phạm vi:** conversation gắn với version, messages, runs, SSE streaming events, lưu run events (trace), cancel.

### F010 — Web Foundation & Playground

- **Phạm vi:** Next.js skeleton, login, danh sách Agent, import, playground chat streaming, trace/event inspector, types sinh từ OpenAPI.

### F011 — Tool Approval (Human-in-the-Loop)

- **Phạm vi:** approval policy, pause run và persist, approval record gắn payload hash, người dùng và thời hạn, API approve/reject, resume, idempotency key.

### F012 — Knowledge Base & Basic RAG

- **Phạm vi:** knowledge base, upload TXT/MD/PDF, chunking, embeddings, pgvector, retrieval vào context (untrusted) kèm citations.

### F013 — Short-term Memory & Token Budgeting

- **Phạm vi:** token budgeting, truncation, conversation summary, context inspection.

### F014 — Workflow Engine Core

- **Phạm vi:** Workflow Definition, graph validation, safe expression language, các node cơ bản, checkpoint, pause/resume, workflow events.

### F015 — Intents, Entities & Slot Filling

- **Phạm vi:** intent/entity/slot definitions, slot_filling node, sửa và cập nhật slot, policies cơ bản (clarify, confirm, fallback).

### F016 — Hybrid Mode & Customer Support Reference Agent

- **Phạm vi:** hybrid execution, human_approval node, Customer Support Agent hoàn chỉnh (hỏi đáp RAG + quy trình hoàn tiền), bộ scenario cho các behavior bắt buộc (`PROJECT_BRIEF.md` §9).

### F017 — Second Reference Agent

- **Phạm vi:** Restaurant Assistant tối giản (booking slot filling + tool giả lập), chứng minh MVP Success Criterion #1 mà không sửa runtime.
