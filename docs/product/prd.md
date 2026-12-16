# Agent Studio — Product Requirements Document

> Trạng thái: Draft v0.1 · Nguồn gốc: `PROJECT_BRIEF.md` §5–18, §21
> Tài liệu này mô tả **WHAT** ở mức sản phẩm. Chi tiết từng feature nằm trong `specs/NNN-*/spec.md`.
> Thứ tự triển khai xem `roadmap.md`. Thiết kế kỹ thuật xem `docs/architecture/` và `docs/adr/`.

## 1. Quy ước

- Mỗi requirement có ID dạng `FR-<MODULE>-<NNN>` hoặc `NFR-<AREA>-<NNN>`.
- **Phạm vi:** `MVP` thuộc MVP · `Later` để sau MVP · `Out` nằm ngoài phạm vi hiện tại.
- **Feature:** feature trong roadmap dự kiến hiện thực requirement (có thể đổi khi lập kế hoạch).
- Requirement ở đây là *ý định sản phẩm*. Acceptance criteria chính thức được viết trong spec của từng feature.

## 2. Khái niệm cốt lõi (glossary)

| Thuật ngữ | Định nghĩa |
|---|---|
| **Agent Package** | Thư mục hoặc bundle dùng để *authoring* (YAML + prompts + workflows…), có tham chiếu file. Định dạng trao đổi, import/export và GitOps. |
| **Agent Definition** | Dạng *đã resolve và chuẩn hóa* (mọi tham chiếu đã inline), validate theo schema `agentstudio/v1`. Runtime chỉ nhận dạng này. (ADR-0004) |
| **Agent Version** | Snapshot bất biến của một Agent Definition, được tạo khi publish. Số version do platform gán. (ADR-0004, ADR-0005) |
| **Draft** | Agent Definition đang được chỉnh sửa, có thể thay đổi, chưa publish. |
| **Conversation** | Một phiên hội thoại, được gắn cố định với một Agent Version. |
| **Run** | Một lần runtime xử lý một input (một lượt), có thể pause/resume. Phát ra các runtime events. |
| **Tool** | Capability có contract (input/output schema, policy) mà Agent có thể gọi. Handler được tham chiếu bằng **registry key**, không phải import path. |
| **Workspace** | Đơn vị cô lập dữ liệu và quyền truy cập. |

## 3. Functional Requirements

### 3.1 Agent Definition & Validation (`DEF`)

| ID | Requirement | Phạm vi | Feature |
|---|---|---|---|
| FR-DEF-001 | Có schema Agent Definition dạng typed, versioned (`apiVersion`), sinh được JSON Schema | MVP | F001 |
| FR-DEF-002 | Load Agent Package từ thư mục, resolve file tham chiếu, chuẩn hóa thành Agent Definition | MVP | F001 |
| FR-DEF-003 | Từ chối định nghĩa không hợp lệ, lỗi có mã, vị trí (path) và thông điệp rõ ràng | MVP | F001 |
| FR-DEF-004 | Chặn path traversal, symlink ra ngoài package, file quá lớn hoặc sai loại. Không thực thi code khi import | MVP | F001 |
| FR-DEF-005 | Validate tham chiếu chéo (tools, workflow graph, knowledge collections) khi các module tương ứng tồn tại | MVP | F005, F012, F014 |
| FR-DEF-006 | Cơ chế migration giữa các `apiVersion` của schema | Later | — |
| FR-DEF-007 | Export Agent Definition trở lại thành Agent Package (round-trip) | MVP | F008 |

### 3.2 Agent Runtime (`RT`)

| ID | Requirement | Phạm vi | Feature |
|---|---|---|---|
| FR-RT-001 | Một runtime dùng chung thực thi mọi Agent từ Agent Definition, không có code riêng cho từng Agent | MVP | F002 |
| FR-RT-002 | Component registries (model providers, tools, sau này là nodes/memory/retrieval/guardrails/evaluators) đăng ký theo identifier | MVP | F002, F005 |
| FR-RT-003 | Mock LLM provider deterministic dùng cho test | MVP | F002 |
| FR-RT-004 | Phát structured runtime events (run, message, model, tool, workflow, approval) có sequence number | MVP | F002, F009 |
| FR-RT-005 | Giới hạn runtime: max iterations, timeout, token budget | MVP | F002, F005 |
| FR-RT-006 | Execution modes: autonomous (tool loop), workflow, hybrid | MVP | F005, F014, F016 |
| FR-RT-007 | Multi-agent orchestration (router, supervisor, delegation, handoff) | Later | — |
| FR-RT-008 | Identity và permission trong runtime context luôn do backend cung cấp, không bao giờ lấy từ output của LLM | MVP | F005, F007 |

### 3.3 LLM Gateway (`LLM`)

| ID | Requirement | Phạm vi | Feature |
|---|---|---|---|
| FR-LLM-001 | Interface provider thống nhất: chat, streaming, tool/function calling, structured output | MVP | F002, F004 |
| FR-LLM-002 | Một provider thật (chọn ở F004) | MVP | F004 |
| FR-LLM-003 | Chuẩn hóa lỗi provider, timeout, retry có backoff | MVP | F004 |
| FR-LLM-004 | Theo dõi token usage và ước tính chi phí | MVP | F004 |
| FR-LLM-005 | Thêm providers (OpenAI, Anthropic, Google, OpenAI-compatible, Ollama) | Later | — |
| FR-LLM-006 | Fallback giữa models chỉ khi được cấu hình rõ ràng, không tự chuyển dữ liệu sang provider khác | Later | — |

### 3.4 Agent Management (`MGT`)

| ID | Requirement | Phạm vi | Feature |
|---|---|---|---|
| FR-MGT-001 | CRUD Agent (create, list, get, update draft, archive) trong workspace | MVP | F008 |
| FR-MGT-002 | Import Agent Package → tạo draft mới. Import không bao giờ ghi đè version đã publish | MVP | F008 |
| FR-MGT-003 | Lifecycle Draft → Validated → Published → Archived | MVP | F008 |
| FR-MGT-004 | Publish tạo Agent Version bất biến, số version do platform gán | MVP | F008 |
| FR-MGT-005 | Rollback = trỏ active version về một version cũ (không sửa snapshot) | MVP | F008 |
| FR-MGT-006 | Version history, version comparison (diff) | MVP (history) / Later (diff UI) | F008 |
| FR-MGT-007 | Clone Agent, Agent templates | Later | — |

### 3.5 Conversation Engine (`CONV`)

| ID | Requirement | Phạm vi | Feature |
|---|---|---|---|
| FR-CONV-001 | Hội thoại nhiều lượt, lưu trữ conversation và messages | MVP | F009 |
| FR-CONV-002 | Streaming response (SSE) | MVP | F009 |
| FR-CONV-003 | Conversation gắn với Agent Version cụ thể, không đổi version giữa chừng | MVP | F009 |
| FR-CONV-004 | Cancel run đang chạy | MVP | F009 |
| FR-CONV-005 | Context Builder: system instructions, persona, policies, recent messages, tools, workflow state | MVP | F002, F013 |
| FR-CONV-006 | Token budgeting, truncation, conversation summarization | MVP (cơ bản) | F013 |
| FR-CONV-007 | Phân biệt trusted instructions với untrusted content (user input, tài liệu RAG, tool results) | MVP | F002, F012 |
| FR-CONV-008 | Human handoff, human takeover | Later | — |

### 3.6 Conversational AI Design (`CAD`)

| ID | Requirement | Phạm vi | Feature |
|---|---|---|---|
| FR-CAD-001 | Persona (role, tone, language, boundaries) trong Agent Definition | MVP | F001 |
| FR-CAD-002 | Intents, entities, slots (type, required, validation, collection/retry prompts) | MVP | F015 |
| FR-CAD-003 | Slot filling, cho phép sửa thông tin và cung cấp nhiều slot trong một lượt | MVP | F015 |
| FR-CAD-004 | Conversation policies: clarification, confirmation, fallback, error recovery | MVP (cơ bản) | F015, F016 |
| FR-CAD-005 | Các tình huống conversation repair được mô tả thành test scenarios | MVP | F016 |
| FR-CAD-006 | Intent classification và slot filling có thể bật/tắt theo từng Agent | MVP | F015 |

### 3.7 Tools & Human-in-the-Loop (`TOOL`, `HITL`)

| ID | Requirement | Phạm vi | Feature |
|---|---|---|---|
| FR-TOOL-001 | Tool Definition: id, description, input/output schema, timeout, side-effect class, approval policy | MVP | F005 |
| FR-TOOL-002 | Tool Registry. Handler là registered Python handler tra cứu theo key | MVP | F005 |
| FR-TOOL-003 | Validate tool arguments do LLM sinh trước khi thực thi | MVP | F005 |
| FR-TOOL-004 | Tool có side effect cần approval thì không chạy khi chưa được duyệt | MVP | F011 |
| FR-TOOL-005 | Approval gắn với action, payload (hash), người dùng và thời hạn. Payload đổi thì cần duyệt lại | MVP | F011 |
| FR-TOOL-006 | Retry không gây giao dịch trùng (idempotency key) | MVP | F011 |
| FR-TOOL-007 | HTTP tools (có chống SSRF), MCP tools, Agent-as-tool | Later | — |
| FR-TOOL-008 | Tool có side effect chạy ở mock/sandbox mode trong Playground | MVP | F010, F011 |

### 3.8 Knowledge & Memory (`KB`, `MEM`)

| ID | Requirement | Phạm vi | Feature |
|---|---|---|---|
| FR-KB-001 | Tạo knowledge base, upload TXT/Markdown/PDF | MVP | F012 |
| FR-KB-002 | Chunking, embeddings, vector search (pgvector) | MVP | F012 |
| FR-KB-003 | Retrieval đưa vào context dưới dạng untrusted, kèm source citations | MVP | F012 |
| FR-KB-004 | Hybrid search, reranking, DOCX/CSV/HTML, re-indexing, retrieval evaluation | Later | — |
| FR-MEM-001 | Short-term memory: sliding window và summary | MVP | F013 |
| FR-MEM-002 | Long-term memory có chính sách privacy, retention, deletion | Later | — |

### 3.9 Workflow Engine (`WF`)

| ID | Requirement | Phạm vi | Feature |
|---|---|---|---|
| FR-WF-001 | Workflow Definition dạng graph (nodes, edges, entrypoint, state schema) | MVP | F014 |
| FR-WF-002 | Validate graph (node tồn tại, reachable, không có vòng lặp không kiểm soát) | MVP | F014 |
| FR-WF-003 | Condition dùng expression language an toàn, giới hạn. Không dùng `eval` | MVP | F014 |
| FR-WF-004 | Checkpoint, pause/resume (chờ approval hoặc input) | MVP | F014 |
| FR-WF-005 | Node types cơ bản: start, end, llm, tool, condition, response, variable, slot_filling, human_approval | MVP | F014, F015, F016 |
| FR-WF-006 | Sub-workflow, parallel, error handler nâng cao | Later | — |
| FR-WF-007 | Visual Flow Builder (chỉ là editor của Workflow Definition) | Later | — |

### 3.10 Playground, Evaluation & Observability (`PG`, `EVAL`, `OBS`)

| ID | Requirement | Phạm vi | Feature |
|---|---|---|---|
| FR-PG-001 | Chat với draft hoặc published version, có streaming, reset conversation | MVP | F010 |
| FR-PG-002 | Xem events, tool calls/results, context, token và latency theo từng run | MVP | F010 |
| FR-EVAL-001 | Scenario test format (multi-turn, assertions về response, tool calls, state) | MVP | F003 |
| FR-EVAL-002 | Chạy scenarios với mock provider trong CI (deterministic) | MVP | F003 |
| FR-EVAL-003 | Live-model evaluation chạy riêng, opt-in | MVP (cơ bản) | F004 |
| FR-EVAL-004 | LLM-as-a-Judge, human eval, evaluation dashboard, version comparison | Later | — |
| FR-OBS-001 | Lưu run events làm execution trace | MVP | F009 |
| FR-OBS-002 | Redact dữ liệu nhạy cảm trước khi gửi ra observability provider bên ngoài | Later | — |
| FR-OBS-003 | Analytics dashboard, tích hợp Langfuse | Later | — |

### 3.11 Identity & Workspace (`IAM`)

| ID | Requirement | Phạm vi | Feature |
|---|---|---|---|
| FR-IAM-001 | Đăng ký và đăng nhập cơ bản, session an toàn | MVP | F007 |
| FR-IAM-002 | Workspace và membership. Mọi resource thuộc một workspace | MVP | F007 |
| FR-IAM-003 | Roles (Owner, Admin, Developer, Designer, Viewer). MVP có thể rút gọn | MVP (rút gọn) | F007 |
| FR-IAM-004 | API keys, audit logs đầy đủ, SSO | Later | — |

### 3.12 Deployment (`DEP`)

| ID | Requirement | Phạm vi | Feature |
|---|---|---|---|
| FR-DEP-001 | Public API theo deployment, API keys, rate limiting, chat widget, environments | Later | — |
| FR-DEP-002 | Voice Agent, SDK, GitOps integration | Later | — |

## 4. Non-Functional Requirements

| ID | Requirement |
|---|---|
| NFR-SEC-001 | Authorization và workspace isolation được kiểm tra ở backend cho mọi resource |
| NFR-SEC-002 | Secrets chỉ đọc từ environment hoặc secret store, không commit, không đưa vào events/logs |
| NFR-SEC-003 | Không `eval`, không import động theo input người dùng, không thực thi code người dùng |
| NFR-SEC-004 | Prompt injection mitigation ở runtime level (phân tách trust, tool policy), không chỉ dựa vào prompt |
| NFR-REL-001 | Timeout tường minh cho mọi I/O bên ngoài. Retry có backoff. Side effect idempotent |
| NFR-REL-002 | Run chờ approval/input được persist và resume được sau khi restart |
| NFR-MNT-001 | Module boundaries rõ ràng. Domain không import framework hạ tầng (FastAPI, SQLAlchemy, provider SDK) |
| NFR-MNT-002 | Typed code (type checker trong CI), lint, test tự động trong CI |
| NFR-TST-001 | Mock provider để test AI behavior deterministic. Live tests tách riêng |
| NFR-PRT-001 | Chạy local trên Linux qua Docker Compose theo tài liệu |
| NFR-PERF-001 | Performance targets được đặt theo từng feature, dựa trên đo đạc thực tế. Không hứa SLA thiếu cơ sở |

## 5. MVP

### 5.1 Trong MVP

Features F001–F017 trong `roadmap.md` (milestones M1–M4).

### 5.2 Ngoài MVP

Visual workflow editor đầy đủ, multi-agent phức tạp, realtime voice, marketplace, enterprise SSO, microservices, Kubernetes, billing, distributed execution, thực thi code người dùng tùy ý, MCP, long-term memory, deployment/widget.

### 5.3 MVP Success Criteria

1. Tạo được hai Agent khác nhau mà không sửa Agent Runtime.
2. Import Agent từ YAML và export trở lại được.
3. Agent Definition không hợp lệ bị từ chối với lỗi rõ ràng.
4. Hội thoại nhiều lượt và duy trì context.
5. Truy xuất knowledge base và trích dẫn nguồn.
6. Gọi được registered tools.
7. Tool có side effect quan trọng không chạy khi chưa được xác nhận.
8. Workflow pause và resume được.
9. Publish và rollback được.
10. Agent Run có execution trace đủ để debug.
11. Các conversation scenarios quan trọng được kiểm thử tự động.
12. Không có truy cập chéo workspace trái phép.
13. Chạy được local theo tài liệu hướng dẫn.

## 6. Vấn đề mở

| ID | Câu hỏi | Khi nào cần chốt |
|---|---|---|
| OQ-1 | Provider LLM thật cho MVP (đang chờ PO) | Trước F004 |
| OQ-2 | Embedding provider cho RAG (API hay local model) | Trước F012 |
| OQ-3 | Cách làm auth (tự viết hay dùng thư viện) | Trước F007 |
| OQ-4 | Tool là resource cấp workspace hay khai báo trong package? Snapshot pin tool version thế nào? | Trước F005 |
| OQ-5 | Workflow engine: tự viết interpreter hay compile sang LangGraph | Trước F014 |
| OQ-6 | Ngữ nghĩa immutability: cấu hình bất biến, dữ liệu KB/memory là live | Ghi vào ADR khi làm F008/F012 |
| OQ-7 | License open-source (đề xuất Apache-2.0) và public repo | Trước khi publish repo |
