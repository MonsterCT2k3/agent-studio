# AGENT STUDIO — MASTER PROJECT BRIEF

## 1. Project Overview

**Project Name:** Agent Studio

**Project Type:** Open-source, self-hosted Conversational AI Agent Development Platform.

**Development Methodology:** Spec-Driven Development (SDD), sử dụng GitHub Spec Kit.

**Architecture Philosophy:** Configuration-Driven, Modular, Extensible, API-First, AI-Native.

### 1.1. Giới thiệu dự án

Agent Studio là một nền tảng cho phép người dùng thiết kế, xây dựng, cấu hình, kiểm thử, đánh giá, triển khai và giám sát các Conversational AI Agent.

Thay vì phải viết lại source code cho từng AI Agent, nền tảng cung cấp một Agent Runtime dùng chung, có khả năng khởi tạo và thực thi các Agent dựa trên cấu hình khai báo.

Người dùng có thể xây dựng Agent thông qua:

- File cấu hình YAML/JSON.
- Visual Agent Builder.
- Visual Conversation Flow Builder.
- REST API.
- Developer SDK trong các giai đoạn mở rộng.

Mỗi Agent có thể sở hữu persona, system prompt, model, knowledge base, memory, tools, conversation policies, workflows, guardrails và evaluation dataset riêng.

Sản phẩm lấy cảm hứng từ các nền tảng như Dify, Voiceflow, Botpress, Flowise và các framework như LangGraph, nhưng không đặt mục tiêu sao chép nguyên trạng bất kỳ nền tảng nào.

Mục tiêu là xây dựng một nền tảng độc lập, có kiến trúc rõ ràng, dễ mở rộng và đặc biệt chú trọng Conversational AI Design.

### 1.2. Mục tiêu học tập

Dự án được thực hiện nhằm phát triển kiến thức và kinh nghiệm thực tế trong các lĩnh vực:

- Conversational AI Design.
- AI Agent Architecture.
- Agentic Workflow Design.
- Context Engineering.
- Prompt Engineering.
- Dialogue Management.
- Retrieval-Augmented Generation.
- Tool Calling và Model Context Protocol.
- Multi-Agent Orchestration.
- AI Evaluation.
- AI Observability.
- Software Architecture và System Design.
- Spec-Driven Development.
- AI-assisted Software Engineering.
- Production-ready AI Application Development.

Người phát triển đã có kiến thức nền tảng về AI Agent. Vì vậy, dự án không nên được thiết kế như một tutorial nhập môn mà cần hướng đến việc thực hành đầy đủ vòng đời xây dựng một sản phẩm phần mềm thực tế.

---

## 2. Product Vision

### 2.1. Vấn đề cần giải quyết

Việc phát triển AI Agent hiện nay thường gặp các vấn đề:

- Mỗi Agent được xây dựng bằng một codebase hoặc implementation riêng.
- Prompt, workflow, tools và business logic bị gắn chặt với nhau.
- Thay đổi hành vi Agent thường yêu cầu developer sửa code.
- Khó kiểm soát hành vi hội thoại khi Agent trở nên phức tạp.
- Khó tái sử dụng các thành phần giữa nhiều Agent.
- Thiếu cơ chế versioning, testing và rollback.
- Khó xác định nguyên nhân khi Agent trả lời sai hoặc gọi sai tool.
- Khó đánh giá chất lượng Agent một cách có hệ thống.
- Conversational AI Designer phụ thuộc quá nhiều vào developer.
- Việc tích hợp nhiều LLM provider và external tools thiếu tính nhất quán.

Agent Studio giải quyết các vấn đề trên bằng cách tách biệt định nghĩa Agent khỏi cơ chế thực thi Agent.

### 2.2. Tầm nhìn sản phẩm

Xây dựng một nền tảng mà tại đó người dùng có thể:

1. Tạo Agent mới mà không cần viết lại backend.
2. Thiết kế hành vi hội thoại bằng cấu hình hoặc giao diện trực quan.
3. Kết nối Agent với knowledge base và external tools.
4. Kiểm soát khả năng tự quyết định của LLM.
5. Kiểm thử Agent trước khi triển khai.
6. Quản lý phiên bản và lịch sử thay đổi.
7. Triển khai Agent qua API hoặc chat widget.
8. Theo dõi, phân tích và cải thiện Agent sau khi triển khai.
9. Tái sử dụng các thành phần Agent giữa nhiều dự án.
10. Mở rộng nền tảng bằng code khi cấu hình có sẵn không đáp ứng được yêu cầu.

### 2.3. Định vị sản phẩm

Agent Studio không đơn thuần là:

- Một chatbot.
- Một RAG application.
- Một giao diện gọi LLM API.
- Một prompt management tool.
- Một workflow automation tool.

Agent Studio là một Conversational AI Agent Development Platform bao phủ toàn bộ vòng đời của AI Agent.

**Agent Lifecycle:**

Design → Configure → Validate → Test → Evaluate → Publish → Monitor → Improve.

---

## 3. Target Users

### 3.1. Conversational AI Designer

Có khả năng thiết kế Agent mà không cần trực tiếp thay đổi backend.

Các công việc chính:

- Thiết kế persona.
- Xây dựng system instructions.
- Định nghĩa intents và entities.
- Thiết kế dialogue flows.
- Xây dựng slot-filling strategies.
- Thiết kế fallback và conversation repair.
- Định nghĩa conversation policies.
- Xây dựng test scenarios.
- Đánh giá chất lượng hội thoại.

### 3.2. AI Engineer

Chịu trách nhiệm xây dựng và tối ưu các thành phần AI.

- Model integration.
- Agent orchestration.
- Context management.
- Memory.
- RAG.
- Tool calling.
- Multi-agent systems.
- Guardrails.
- AI evaluation.

### 3.3. Software Developer

Chịu trách nhiệm tích hợp hệ thống và mở rộng platform.

- Custom tools.
- Custom workflow nodes.
- Provider adapters.
- External APIs.
- MCP servers.
- SDK integrations.
- Authentication và authorization.
- Infrastructure và deployment.

### 3.4. Product Manager / Business Owner

- Quản lý Agent.
- Theo dõi hiệu quả hoạt động.
- Kiểm tra chất lượng.
- Quản lý phiên bản.
- Phân tích conversation analytics.
- Xác định các điểm cần cải thiện.

---

## 4. Core Architecture Philosophy

### 4.1. Configuration-Driven Agent Architecture

Agent được định nghĩa bằng cấu hình khai báo, trong khi source code chịu trách nhiệm thực thi cấu hình.

Không tạo một Python class riêng cho mỗi Agent.

Không hardcode persona, system prompt, knowledge base, tools hoặc conversation flow của từng Agent vào Agent Runtime.

Tất cả Agent sử dụng chung một hệ thống runtime và các component có thể tái sử dụng.

### 4.2. Hybrid Architecture

Nền tảng hỗ trợ hai hình thức mở rộng:

**Declarative Configuration:**

- YAML.
- JSON.
- Markdown prompts.
- Visual workflows.
- JSON Schema.

**Programmatic Extension:**

- Python tool handlers.
- Custom workflow nodes.
- Custom memory strategies.
- Custom retrieval strategies.
- Model provider adapters.
- Custom evaluators.
- MCP integrations.

Configuration là phương thức định nghĩa Agent mặc định. Code được sử dụng khi cần bổ sung khả năng mới cho platform.

### 4.3. Agent as Code

Định nghĩa Agent cần có khả năng:

- Export thành file.
- Import từ file.
- Quản lý bằng Git.
- Review thông qua pull request.
- So sánh giữa các phiên bản.
- Kiểm thử tự động.
- Triển khai thông qua CI/CD.
- Tái tạo Agent trong môi trường khác.

### 4.4. Single Source of Truth

Trong môi trường platform đang hoạt động, PostgreSQL là nguồn dữ liệu chính cho Agent Definition.

YAML/JSON đóng vai trò định dạng trao đổi, import/export và hỗ trợ GitOps.

Không duy trì hai nguồn cấu hình độc lập có thể gây xung đột.

Mỗi phiên bản Agent đã publish phải là một snapshot bất biến.

### 4.5. Modular Monolith First

Sử dụng Modular Monolith trong giai đoạn đầu.

Các module có boundary rõ ràng, giao tiếp thông qua interface và application services.

Không sử dụng Microservices chỉ vì muốn kiến trúc trông phức tạp hoặc hiện đại.

Chỉ tách service khi có nhu cầu thực tế về scalability, isolation hoặc deployment.

### 4.6. API-First

Các chức năng của platform phải được cung cấp thông qua API rõ ràng.

Frontend không trực tiếp truy cập database hoặc thực thi business logic thuộc backend.

API contracts cần được định nghĩa, versioning và kiểm thử.

---

## 5. Agent Definition System

Agent Definition là hợp đồng trung tâm của toàn bộ platform.

Tất cả các phương thức tạo Agent đều phải được chuẩn hóa về cùng một schema.

### 5.1. Agent Definition Schema

Một Agent Definition có thể bao gồm:

- Schema version.
- Agent metadata.
- Agent execution mode.
- Model configuration.
- Persona.
- System instructions.
- Prompt templates.
- Conversation policies.
- Intent definitions.
- Entity definitions.
- Slot definitions.
- Memory configuration.
- Knowledge configuration.
- Tool references.
- Workflow definitions.
- Guardrails.
- Evaluation configuration.
- Observability configuration.
- Runtime limits.
- Deployment configuration.

Schema phải được triển khai bằng typed models, có khả năng validation và sinh JSON Schema.

Cần hỗ trợ schema migration khi định dạng Agent Definition thay đổi.

### 5.2. Example Agent Definition

```yaml
apiVersion: agentstudio/v1
kind: Agent

metadata:
  id: customer-support
  name: Customer Support Agent
  version: 1.0.0
  description: Customer support assistant

spec:
  execution_mode: hybrid

  model:
    provider: openai
    name: gpt-4.1-mini
    temperature: 0.2
    max_output_tokens: 2048

  persona:
    role: Customer Support Specialist
    tone: friendly
    language: vi

  instructions:
    source: prompts/system.md

  conversation:
    intents: conversation/intents.yaml
    entities: conversation/entities.yaml
    slots: conversation/slots.yaml
    policies: conversation/policies.yaml

  memory:
    short_term:
      enabled: true
      max_messages: 20
    long_term:
      enabled: true
      strategy: semantic

  knowledge:
    enabled: true
    collections:
      - product-documents
      - refund-policy
    retrieval:
      top_k: 5
      rerank: true

  tools:
    - ref: get_order_status
    - ref: search_products
    - ref: create_refund
      approval_required: true

  workflow:
    source: workflows/main.yaml

  guardrails:
    pii_protection: true
    prompt_injection_detection: true

  runtime:
    max_iterations: 10
    timeout_seconds: 60

  observability:
    tracing: true
    track_tokens: true
    track_latency: true

  evaluation:
    dataset: evaluations/scenarios.yaml
```

Đây là schema minh họa, chưa phải specification chính thức. Schema cuối cùng cần được thiết kế và review thông qua Spec Kit.

Không hardcode tên model cụ thể vào runtime.

### 5.3. Agent Package Structure

```text
agents/
└── customer-support/
    ├── agent.yaml
    ├── prompts/
    │   ├── system.md
    │   ├── intent-classification.md
    │   └── summarization.md
    ├── workflows/
    │   ├── main.yaml
    │   ├── refund.yaml
    │   └── human-handoff.yaml
    ├── conversation/
    │   ├── intents.yaml
    │   ├── entities.yaml
    │   ├── slots.yaml
    │   └── policies.yaml
    ├── tools/
    │   ├── get-order.yaml
    │   └── create-refund.yaml
    ├── knowledge/
    │   └── collections.yaml
    └── evaluations/
        ├── scenarios.yaml
        ├── dataset.jsonl
        └── metrics.yaml
```

Khi import Agent Package, hệ thống phải:

- Kiểm tra schema.
- Kiểm tra các file được tham chiếu.
- Kiểm tra dependencies.
- Kiểm tra tool references.
- Kiểm tra workflow graph.
- Phát hiện cấu hình không hợp lệ.
- Chuẩn hóa thành Agent Definition.
- Lưu snapshot đầy đủ vào hệ thống.

Phiên bản đã publish không được phụ thuộc vào các file có thể thay đổi bên ngoài snapshot.

Không cho phép arbitrary file access, path traversal hoặc arbitrary code execution khi import package.

---

## 6. Agent Execution Modes

### 6.1. Autonomous Agent

Agent sử dụng LLM để tự quyết định hành động tiếp theo.

Execution loop:

User Input → Context Assembly → LLM Decision → Tool Execution → Observation → LLM Decision → Final Response.

Các khả năng:

- Dynamic tool selection.
- Iterative reasoning.
- Dynamic retrieval.
- Task completion.
- Execution limits.
- Tool approval.

Phù hợp với các tác vụ mở, research assistant và personal assistant.

### 6.2. Workflow Agent

Agent thực thi theo workflow được định nghĩa trước.

Các khả năng:

- Deterministic execution.
- Conditional branching.
- Slot filling.
- State transitions.
- Tool execution.
- Human approval.
- Error handling.
- Pause và resume.

Phù hợp với quy trình nghiệp vụ cần kiểm soát như đặt bàn, đặt lịch, hoàn tiền và xử lý đơn hàng.

### 6.3. Hybrid Agent

Kết hợp workflow có kiểm soát với khả năng suy luận linh hoạt của LLM.

Workflow quyết định các bước nghiệp vụ quan trọng.

LLM hỗ trợ:

- Hiểu ý định người dùng.
- Trích xuất thông tin.
- Xử lý câu hỏi ngoài luồng.
- Lựa chọn hành động trong phạm vi được phép.
- Tạo phản hồi tự nhiên.

Đây là execution mode quan trọng nhất đối với Conversational AI trong doanh nghiệp.

### 6.4. Multi-Agent System

Cho phép nhiều Agent phối hợp thực hiện tác vụ.

Các orchestration patterns dự kiến:

- Router.
- Supervisor.
- Agent delegation.
- Agent-as-a-tool.
- Sequential execution.
- Parallel execution.
- Agent handoff.

Cần kiểm soát:

- Shared state.
- Context transfer.
- Agent permissions.
- Maximum delegation depth.
- Execution budget.
- Failure propagation.
- Infinite delegation loops.

Multi-Agent là tính năng mở rộng, không phải điều kiện bắt buộc của MVP.

---

## 7. Core Runtime Architecture

Agent Runtime là thành phần chịu trách nhiệm chuyển Agent Definition thành hành vi thực tế.

### 7.1. Agent Loader

- Load Agent Definition từ database hoặc file.
- Resolve references.
- Normalize configuration.
- Validate schema.
- Load đúng phiên bản Agent.

### 7.2. Agent Validator

- Schema validation.
- Tool reference validation.
- Model configuration validation.
- Workflow validation.
- Dependency validation.
- Permission validation.
- Compatibility validation.

### 7.3. Agent Factory / Compiler

- Khởi tạo các component dựa trên Agent Definition.
- Resolve model providers.
- Resolve memory strategies.
- Resolve tools.
- Compile workflow graph.
- Inject runtime dependencies.
- Tạo executable Agent instance.

### 7.4. Agent Runtime

- Nhận user input.
- Khôi phục conversation state.
- Xây dựng context.
- Thực thi execution mode tương ứng.
- Gọi LLM.
- Thực thi tools.
- Truy xuất knowledge.
- Cập nhật memory.
- Kiểm tra policies.
- Stream response.
- Persist state.
- Emit runtime events.

### 7.5. Component Registry

Cần có các registry độc lập:

- Model Provider Registry.
- Tool Registry.
- Workflow Node Registry.
- Memory Strategy Registry.
- Retrieval Strategy Registry.
- Guardrail Registry.
- Evaluator Registry.

Các component được đăng ký bằng identifier và interface rõ ràng.

Runtime không được thực thi arbitrary Python handler chỉ dựa trên tên được cung cấp bởi người dùng.

### 7.6. Runtime Context

Runtime Context có thể chứa:

- Workspace ID.
- User ID.
- Agent ID.
- Agent version ID.
- Conversation ID.
- Run ID.
- Conversation state.
- Available tools.
- User permissions.
- Runtime limits.
- Trace context.
- Cancellation signal.

Các thông tin định danh và quyền truy cập phải được backend xác thực, không lấy trực tiếp từ tham số do LLM tự sinh.

---

## 8. Functional Modules

### 8.1. Workspace and Authentication

- User registration và login.
- User profile.
- Workspace creation.
- Workspace membership.
- Role-based access control.
- Workspace-level resource isolation.
- API key management.
- Session management.
- Audit logs.

Các role dự kiến:

- Owner.
- Admin.
- Developer.
- Designer.
- Viewer.

Mọi resource phải thuộc workspace phù hợp và được kiểm tra quyền truy cập.

### 8.2. Agent Management

- Create Agent.
- Edit Agent.
- Clone Agent.
- Delete hoặc archive Agent.
- Import Agent Package.
- Export Agent Package.
- Agent configuration validation.
- Draft management.
- Version history.
- Version comparison.
- Publish Agent.
- Rollback Agent.
- Agent templates.

Agent lifecycle:

Draft → Validated → Published → Archived.

Agent đã publish không được chỉnh sửa trực tiếp. Thay đổi phải tạo draft và phiên bản mới.

### 8.3. LLM Gateway

Cung cấp abstraction thống nhất cho nhiều LLM provider.

Các khả năng:

- OpenAI integration.
- Anthropic integration.
- Google model integration.
- OpenAI-compatible endpoints.
- Local models thông qua Ollama hoặc compatible API.
- Streaming.
- Structured output.
- Function calling.
- Token usage tracking.
- Cost tracking.
- Timeout.
- Retry.
- Rate limit handling.
- Model capability detection.
- Provider error normalization.

Fallback giữa các model phải được cấu hình rõ ràng và không được tự động chuyển dữ liệu sang provider khác nếu chưa được phép.

### 8.4. Conversation Engine

- Multi-turn conversation.
- Conversation sessions.
- Conversation history.
- Streaming response.
- Conversation state.
- Context assembly.
- Intent detection.
- Entity extraction.
- Slot filling.
- Dialogue management.
- Conversation interruption.
- Context switching.
- Conversation repair.
- Fallback handling.
- Human handoff.
- Session recovery.
- Conversation cancellation.

Không bắt buộc mọi Agent phải sử dụng intent classification hoặc slot filling. Các component này có thể được bật hoặc tắt tùy Agent.

### 8.5. Conversational AI Design

Đây là một trong những module trọng tâm của dự án.

Hệ thống phải hỗ trợ thiết kế:

**Persona:**

- Role.
- Identity.
- Tone of voice.
- Communication style.
- Language.
- Domain expertise.
- Behavioral boundaries.

**Intent:**

- Intent identifier.
- Description.
- Example utterances.
- Required slots.
- Routing destination.
- Confidence threshold nếu có.
- Fallback behavior.

**Entity:**

- Entity type.
- Extraction strategy.
- Normalization.
- Validation.

**Slot:**

- Data type.
- Required/optional.
- Validation rules.
- Default value.
- Collection prompt.
- Retry prompt.
- Slot persistence.
- Slot reset policy.

**Conversation Policies:**

- Clarification policy.
- Confirmation policy.
- Context switching policy.
- Fallback policy.
- Error recovery policy.
- Escalation policy.
- Human handoff policy.
- Conversation termination policy.

**Conversation Repair:**

- Người dùng cung cấp thông tin không hợp lệ.
- Người dùng sửa lại thông tin đã cung cấp.
- Người dùng thay đổi ý định.
- Người dùng cung cấp nhiều thông tin trong một lượt.
- Người dùng trả lời không liên quan.
- Người dùng đặt câu hỏi ngoài phạm vi.
- Agent hiểu sai ý định.
- External tool không khả dụng.
- Conversation bị gián đoạn và tiếp tục sau đó.

Các trường hợp này cần được mô tả bằng test scenarios cụ thể.

### 8.6. Prompt Management

- System prompt.
- Prompt templates.
- Template variables.
- Prompt composition.
- Prompt versioning.
- Prompt preview.
- Prompt comparison.
- Prompt testing.
- Prompt rollback.
- Prompt injection awareness.

Prompt Engine cần phân biệt trusted instructions với untrusted user input, retrieved documents và tool results.

Không coi nội dung từ RAG hoặc tool results là system instructions.

### 8.7. Context Engineering

Xây dựng Context Builder có trách nhiệm tổng hợp:

- System instructions.
- Agent persona.
- Conversation policies.
- Recent messages.
- Conversation summary.
- Relevant long-term memories.
- Retrieved knowledge.
- Available tool definitions.
- Current workflow state.
- User-provided context.

Cần hỗ trợ:

- Token budgeting.
- Context prioritization.
- Context truncation.
- Conversation summarization.
- Selective memory retrieval.
- Tool filtering.
- Context inspection.
- Context isolation.

Không đưa toàn bộ dữ liệu vào LLM context một cách không kiểm soát.

### 8.8. Memory System

**Short-term Memory:**

- Conversation history.
- Recent messages.
- Sliding window.
- Conversation summary.
- Working memory.
- Current task state.

**Long-term Memory:**

- User preferences.
- Relevant facts.
- Semantic memory.
- Episodic memory.
- Memory retrieval.
- Memory update.
- Memory deduplication.
- Memory expiration.
- Memory deletion.

Cần phân biệt conversation history, workflow state và long-term memory.

Memory không được tự động lưu mọi thông tin người dùng cung cấp.

Phải có chính sách về privacy, retention, deletion và workspace/user isolation.

### 8.9. Knowledge Base and RAG

- Knowledge base creation.
- Document upload.
- Document parsing.
- Document metadata.
- Chunking strategies.
- Embedding generation.
- Vector indexing.
- Semantic search.
- Keyword search.
- Hybrid search.
- Metadata filtering.
- Reranking.
- Retrieval configuration.
- Source citations.
- Document versioning.
- Re-indexing.
- Background ingestion jobs.
- Retrieval testing.
- Retrieval evaluation.

Định dạng tài liệu dự kiến:

- PDF.
- TXT.
- Markdown.
- DOCX.
- CSV.
- HTML.
- Website content trong giai đoạn mở rộng.

Cần kiểm soát document permissions, file size, content type và prompt injection từ tài liệu.

### 8.10. Tool Calling

Tool là capability có thể được Agent sử dụng để tương tác với hệ thống bên ngoài.

Mỗi Tool Definition cần có:

- Tool ID.
- Name.
- Description.
- Input schema.
- Output schema nếu phù hợp.
- Execution type.
- Timeout.
- Retry policy.
- Required permissions.
- Approval policy.
- Side-effect classification.
- Idempotency policy.

Tool execution types:

- Registered Python handler.
- HTTP API.
- MCP tool.
- Another Agent.
- Controlled database operation.
- Custom plugin trong giai đoạn mở rộng.

Ví dụ:

```yaml
id: get_order_status
description: Retrieve the status of an order

input_schema:
  type: object
  properties:
    order_id:
      type: string
  required:
    - order_id

execution:
  type: python
  handler: orders.get_order_status

policy:
  side_effect: read_only
  approval_required: false

timeout_seconds: 10
```

Tool execution phải được backend kiểm tra quyền, validate input và áp dụng policy.

Không tin tưởng trực tiếp tham số do LLM tạo ra.

Các thao tác có side effect quan trọng phải hỗ trợ explicit user confirmation.

Retry không được gây duplicate transactions.

### 8.11. Model Context Protocol Integration

Agent Studio cần có khả năng kết nối với MCP servers.

Các chức năng:

- MCP server registration.
- Connection management.
- Tool discovery.
- Tool schema normalization.
- Tool execution.
- Authentication.
- Timeout.
- Error handling.
- Permission control.
- Tool filtering.
- Connection health monitoring.

MCP tools cần được chuyển về Tool Definition thống nhất của platform.

MCP server không được mặc định tin cậy. Cần kiểm soát credentials, network access và tool permissions.

MCP Server capabilities của chính Agent Studio có thể được xem xét trong giai đoạn mở rộng.

### 8.12. Workflow Engine

Workflow được biểu diễn dưới dạng graph có cấu trúc.

Mỗi workflow bao gồm:

- Workflow ID.
- Entry point.
- Nodes.
- Edges.
- State schema.
- Input schema.
- Output schema.
- Execution policies.

Node types dự kiến:

- Start.
- End.
- LLM.
- Agent.
- Tool.
- Condition.
- Router.
- Intent classification.
- Entity extraction.
- Slot filling.
- Knowledge retrieval.
- Memory retrieval.
- Memory update.
- Variable assignment.
- Structured output.
- Response.
- Human approval.
- Human handoff.
- Sub-workflow.
- Parallel execution.
- Error handler.

Workflow Engine cần hỗ trợ:

- Graph validation.
- Node reference validation.
- Conditional branching.
- State propagation.
- Controlled loops.
- Checkpointing.
- Pause và resume.
- Timeout.
- Cancellation.
- Error handling.
- Execution tracing.

Không sử dụng Python eval hoặc thực thi arbitrary expressions từ người dùng.

Condition expressions cần sử dụng một expression language giới hạn và an toàn.

### 8.13. Visual Flow Builder

Cung cấp giao diện trực quan để thiết kế workflow.

Các chức năng:

- Drag and drop nodes.
- Connect nodes.
- Configure node properties.
- Define conditions.
- Define variables.
- Inspect workflow state.
- Validate workflow.
- Preview execution.
- Test individual nodes.
- Display execution path.
- Import/export workflow.
- Undo/redo.
- Workflow versioning.

Visual Flow Builder chỉ là một giao diện chỉnh sửa Workflow Definition.

Không xây dựng một execution engine riêng cho visual workflows.

### 8.14. Human-in-the-Loop

- User confirmation.
- Tool approval.
- Manual review.
- Workflow pause.
- Workflow resume.
- Approval expiration.
- Approval rejection.
- Human escalation.
- Human takeover.
- Conversation transfer.

Cần lưu trạng thái execution trước khi chờ approval.

Approval phải gắn với action cụ thể, payload cụ thể, người dùng cụ thể và thời hạn phù hợp.

Nếu action payload thay đổi, cần yêu cầu approval mới.

### 8.15. Multi-Agent Orchestration

- Agent routing.
- Supervisor Agent.
- Specialist Agents.
- Agent delegation.
- Agent handoff.
- Agent-as-a-tool.
- Shared context có kiểm soát.
- Sequential execution.
- Parallel execution.
- Execution budget.
- Delegation limits.

Mỗi Agent con phải giữ được permission boundary của nó.

Không cho phép Agent con mở rộng quyền của Agent cha hoặc truy cập dữ liệu ngoài phạm vi được cấp.

### 8.16. Agent Playground

Playground là môi trường để Designer và Developer kiểm thử Agent.

Các chức năng:

- Chat với Agent draft.
- Chat với published version.
- Streaming response.
- Reset conversation.
- Model configuration override có kiểm soát.
- Prompt preview.
- Context inspection.
- Conversation state inspection.
- Tool call inspection.
- Tool result inspection.
- Retrieved documents inspection.
- Workflow execution visualization.
- Token usage.
- Latency.
- Cost.
- Error inspection.
- Run comparison.

Playground phải hỗ trợ debug thông qua structured traces và execution events.

Không phụ thuộc vào việc truy xuất private chain-of-thought của LLM.

Các tool có side effect nên chạy ở sandbox hoặc mock mode trong môi trường test.

### 8.17. AI Evaluation Framework

Evaluation phải được xem là thành phần cốt lõi, không phải tính năng bổ sung sau khi hoàn thành Agent.

Các chức năng:

- Evaluation dataset management.
- Golden dataset.
- Single-turn evaluation.
- Multi-turn evaluation.
- Scenario-based testing.
- Expected tool call validation.
- Expected state validation.
- Expected response validation.
- Rule-based evaluators.
- LLM-as-a-Judge.
- Human evaluation.
- Batch evaluation.
- Regression testing.
- Version comparison.
- Evaluation reports.
- CI integration.

Các metrics dự kiến:

- Intent accuracy.
- Entity extraction accuracy.
- Slot filling accuracy.
- Task success rate.
- Tool selection accuracy.
- Tool argument accuracy.
- Groundedness.
- Answer relevance.
- Context retention.
- Conversation policy compliance.
- Safety compliance.
- Fallback effectiveness.
- Latency.
- Token usage.
- Cost per task.

Cần ưu tiên deterministic assertions cho các hành vi có thể kiểm chứng trực tiếp.

LLM-as-a-Judge chỉ là một phương thức đánh giá bổ sung, cần rubric rõ ràng và không được coi là tuyệt đối chính xác.

### 8.18. Guardrails and Safety

- Input validation.
- Output validation.
- Prompt injection mitigation.
- PII protection.
- Sensitive data redaction.
- Tool permission enforcement.
- Tool argument validation.
- Content policies.
- Structured output validation.
- Runtime iteration limits.
- Token budget.
- Cost budget.
- Execution timeout.
- Human approval.
- Data isolation.
- Audit logging.

Guardrails phải được thực thi ở application/runtime level khi có thể.

Không chỉ dựa vào system prompt để đảm bảo security.

### 8.19. Observability and Analytics

Hệ thống cần cung cấp structured tracing cho từng Agent Run.

Thông tin trace:

- Agent ID.
- Agent version.
- Conversation ID.
- Run ID.
- Model calls.
- Tool calls.
- Retrieval operations.
- Workflow node executions.
- State transitions.
- Approval events.
- Errors.
- Latency.
- Token usage.
- Estimated cost.

Dashboard analytics:

- Total conversations.
- Active users.
- Task success rate.
- Tool failure rate.
- Fallback rate.
- Human handoff rate.
- Average latency.
- Token consumption.
- Estimated cost.
- Popular intents.
- Failed intents.
- Conversation completion rate.

Sensitive information phải được redacted trước khi gửi đến observability provider.

### 8.20. Agent Deployment

- Publish Agent.
- Immutable version snapshots.
- Deployment environments.
- API endpoints.
- API keys.
- Rate limiting.
- Embeddable chat widget.
- Version selection.
- Rollback.
- Deployment status.
- Deployment history.
- Health checks.

Mỗi conversation nên được gắn với Agent version cụ thể để đảm bảo hành vi nhất quán.

Không tự động thay đổi version giữa một workflow đang thực thi.

### 8.21. Voice Agent

Đây là tính năng advanced.

Các chức năng dự kiến:

- Speech-to-text.
- Text-to-speech.
- Voice activity detection.
- Streaming audio.
- Realtime conversation.
- Interruption handling.
- Turn-taking.
- Voice session management.
- Voice-specific latency optimization.

Voice Agent cần sử dụng lại Agent Runtime và Conversation Engine hiện có thay vì xây dựng toàn bộ hệ thống riêng.

---

## 9. Conversation Workflow Example

Ví dụ: Customer Support Agent xử lý yêu cầu hoàn tiền.

```yaml
id: refund
entrypoint: collect_information

nodes:
  collect_information:
    type: slot_filling
    slots:
      - order_id
      - refund_reason
    next: check_eligibility

  check_eligibility:
    type: tool
    tool: check_refund_eligibility
    next: eligibility_router

  eligibility_router:
    type: condition
    cases:
      - when: state.eligible == true
        next: confirmation
    default: reject

  confirmation:
    type: human_approval
    on_approved: execute_refund
    on_rejected: end

  execute_refund:
    type: tool
    tool: create_refund
    on_success: success
    on_error: failure

  success:
    type: response
    template: refund_success
    next: end

  reject:
    type: response
    template: refund_rejected
    next: end

  failure:
    type: response
    template: refund_failed
    next: end

  end:
    type: end
```

Các behavior bắt buộc:

- Không gọi tool hoàn tiền khi thiếu thông tin.
- Không hoàn tiền nếu đơn hàng không đủ điều kiện.
- Không hoàn tiền nếu chưa được người dùng xác nhận.
- Không hoàn tiền trùng lặp khi retry.
- Không thông báo thành công nếu tool thực thi thất bại.
- Cho phép người dùng thay đổi thông tin trước khi xác nhận.
- Lưu trạng thái khi workflow đang chờ confirmation.

---

## 10. Example Agents

Platform cần được kiểm chứng bằng các Agent thực tế thay vì chỉ xây dựng các tính năng riêng lẻ.

### 10.1. Customer Support Agent

Agent đầu tiên và là reference implementation chính.

Các chức năng:

- Trả lời câu hỏi về sản phẩm.
- Tra cứu knowledge base.
- Kiểm tra trạng thái đơn hàng.
- Xử lý yêu cầu đổi trả.
- Thu thập thông tin còn thiếu.
- Kiểm tra điều kiện hoàn tiền.
- Yêu cầu xác nhận.
- Thực thi refund tool trong môi trường giả lập.
- Human handoff.

Mục đích kiểm chứng:

- RAG.
- Intent detection.
- Slot filling.
- Tool calling.
- Workflow execution.
- Human approval.
- Error recovery.
- Evaluation.

### 10.2. Restaurant Assistant Agent

Các chức năng:

- Tìm kiếm nhà hàng.
- Tư vấn món ăn.
- Truy vấn thực đơn.
- Ghi nhớ sở thích.
- Xử lý dietary preferences.
- Kiểm tra thông tin đặt bàn.
- Thu thập ngày, giờ và số lượng khách.
- Xác nhận thông tin đặt bàn.
- Thực thi booking tool giả lập.

Mục đích kiểm chứng:

- Multi-turn conversation.
- Context management.
- Memory.
- Recommendation.
- Entity extraction.
- Slot filling.
- Conversation repair.
- Tool calling.

### 10.3. Personal Productivity Agent

Các chức năng:

- Quản lý công việc.
- Quản lý lịch.
- Tìm kiếm tài liệu.
- Soạn email.
- Điều phối các Agent chuyên biệt.
- Kết nối MCP servers.
- Thực hiện tác vụ nhiều bước.

Mục đích kiểm chứng:

- Autonomous execution.
- Multi-agent orchestration.
- MCP integration.
- Planning.
- Delegation.
- Tool permissions.
- Human approval.

Ba Agent phải sử dụng chung platform và runtime.

Không xây dựng ba codebase Agent độc lập.

Các external business systems có thể sử dụng mock services trong giai đoạn đầu để giảm phụ thuộc và kiểm thử an toàn.

---

## 11. System Architecture

### 11.1. Presentation Layer

- Web dashboard.
- Agent editor.
- Visual workflow builder.
- Knowledge management.
- Tool management.
- Playground.
- Evaluation dashboard.
- Analytics dashboard.
- Chat widget.

### 11.2. API Layer

- Authentication.
- Authorization.
- REST APIs.
- Request validation.
- Response serialization.
- Streaming endpoints.
- Rate limiting.
- Error handling.

### 11.3. Application Layer

- Agent management services.
- Conversation services.
- Knowledge services.
- Tool management services.
- Workflow services.
- Evaluation services.
- Deployment services.
- Workspace services.

### 11.4. Domain and Runtime Layer

- Agent Definition.
- Agent Factory.
- Agent Runtime.
- Conversation Engine.
- Context Builder.
- Prompt Engine.
- Workflow Engine.
- Memory interfaces.
- Tool interfaces.
- Model provider interfaces.
- Policy Engine.
- Evaluation interfaces.

### 11.5. Infrastructure Layer

- PostgreSQL repositories.
- Redis adapters.
- LLM provider adapters.
- Vector search adapters.
- Object storage adapters.
- MCP clients.
- External API clients.
- Background workers.
- Observability adapters.

### 11.6. Dependency Rules

Domain logic không phụ thuộc trực tiếp vào:

- FastAPI.
- SQLAlchemy.
- LangGraph.
- LiteLLM.
- Redis.
- External provider SDKs.

Application và domain sử dụng interface phù hợp.

Infrastructure triển khai các interface đó.

Không cần áp dụng abstraction một cách máy móc. Chỉ tạo abstraction tại những boundary có nhu cầu thay thế, kiểm thử hoặc mở rộng rõ ràng.

---

## 12. Proposed Technology Stack

Đây là technology stack đề xuất, cần được xác nhận trong technical planning.

| Component | Technology |
|---|---|
| Frontend | Next.js |
| Frontend Language | TypeScript |
| UI | Tailwind CSS, shadcn/ui |
| Visual Workflow | React Flow |
| Backend | Python, FastAPI |
| Validation | Pydantic |
| ORM | SQLAlchemy |
| Database Migration | Alembic |
| Agent Orchestration | LangGraph |
| LLM Gateway | LiteLLM |
| Database | PostgreSQL |
| Vector Search | pgvector |
| Cache | Redis |
| Background Jobs | Celery |
| Object Storage | S3-compatible storage / MinIO |
| MCP | MCP Python SDK |
| AI Observability | Langfuse |
| AI Evaluation | DeepEval và custom evaluators |
| Backend Testing | Pytest |
| Frontend Testing | Vitest |
| End-to-End Testing | Playwright |
| Python Package Management | uv |
| JavaScript Package Management | pnpm |
| Infrastructure | Docker Compose |
| CI/CD | GitHub Actions |
| Development Methodology | GitHub Spec Kit |

### Technology Selection Principles

- Ưu tiên open-source và self-hosted.
- Ưu tiên công nghệ có ecosystem tốt.
- Không khóa platform vào một LLM provider.
- Không phụ thuộc quá chặt vào một Agent framework.
- Không thêm dependency nếu chưa có nhu cầu.
- Không triển khai Redis, Celery, MinIO hoặc Langfuse ngay từ đầu nếu feature hiện tại chưa cần.
- Kiểm tra documentation, compatibility và license trước khi lựa chọn dependency.
- Ghi lại các quyết định kỹ thuật quan trọng bằng Architecture Decision Records.

---

## 13. Proposed Repository Structure

Sử dụng monorepo.

```text
agent-studio/
├── .specify/
│   ├── memory/
│   │   └── constitution.md
│   ├── scripts/
│   └── templates/
│
├── specs/
│
├── docs/
│   ├── product/
│   │   ├── vision.md
│   │   ├── prd.md
│   │   └── roadmap.md
│   ├── architecture/
│   ├── conversation-design/
│   ├── adr/
│   └── development/
│
├── apps/
│   ├── web/
│   └── api/
│       ├── src/
│       │   ├── modules/
│       │   │   ├── auth/
│       │   │   ├── workspaces/
│       │   │   ├── agents/
│       │   │   ├── conversations/
│       │   │   ├── knowledge/
│       │   │   ├── memory/
│       │   │   ├── tools/
│       │   │   ├── workflows/
│       │   │   ├── evaluations/
│       │   │   └── deployments/
│       │   ├── core/
│       │   └── main.py
│       └── tests/
│
├── packages/
│   ├── agent-runtime/
│   ├── llm-gateway/
│   ├── agent-schema/
│   ├── shared-types/
│   └── ui/
│
├── examples/
│   ├── agents/
│   │   ├── customer-support/
│   │   ├── restaurant-assistant/
│   │   └── personal-assistant/
│   └── mock-services/
│
├── evaluations/
│   ├── datasets/
│   ├── scenarios/
│   └── reports/
│
├── tests/
│   ├── integration/
│   ├── e2e/
│   └── contract/
│
├── infrastructure/
│   ├── docker/
│   └── migrations/
│
├── scripts/
├── .github/
│   └── workflows/
│
├── AGENTS.md
├── CLAUDE.md
├── PROJECT_BRIEF.md
├── README.md
├── .env.example
├── .gitignore
├── docker-compose.yml
└── LICENSE
```

Đây là target structure, không phải yêu cầu tạo tất cả thư mục ngay lập tức.

Repository cần phát triển dần theo từng feature.

Các Python package và TypeScript package phải có dependency management phù hợp với ecosystem của chúng.

---

## 14. Data Model Overview

Các entities dự kiến:

**Identity and Workspace:**

- users
- workspaces
- workspace_members
- roles
- api_keys

**Agent Management:**

- agents
- agent_versions
- agent_deployments
- agent_templates

**Conversation:**

- conversations
- conversation_messages
- conversation_states
- agent_runs
- run_events
- workflow_checkpoints

**Tools:**

- tools
- tool_versions
- tool_executions
- tool_approvals
- mcp_connections

**Knowledge:**

- knowledge_bases
- documents
- document_versions
- document_chunks
- document_embeddings
- ingestion_jobs

**Memory:**

- memories
- memory_embeddings
- memory_events

**Evaluation:**

- evaluation_datasets
- evaluation_cases
- evaluation_runs
- evaluation_results

**Observability:**

- usage_records
- audit_logs
- execution_metrics

Agent Definition và version snapshots có thể sử dụng PostgreSQL JSONB kết hợp với relational columns cho metadata, ownership và indexing.

Data model chính thức cần được thiết kế theo từng feature.

Không tạo tất cả database tables ngay từ giai đoạn foundation.

---

## 15. API Design

API cần được versioning.

Ví dụ API groups:

```text
/api/v1/auth
/api/v1/workspaces
/api/v1/agents
/api/v1/agent-versions
/api/v1/conversations
/api/v1/runs
/api/v1/tools
/api/v1/mcp-connections
/api/v1/knowledge-bases
/api/v1/documents
/api/v1/workflows
/api/v1/memories
/api/v1/evaluations
/api/v1/deployments
/api/v1/analytics
```

Ví dụ Agent APIs:

```text
POST   /api/v1/agents
GET    /api/v1/agents
GET    /api/v1/agents/{agent_id}
PATCH  /api/v1/agents/{agent_id}
DELETE /api/v1/agents/{agent_id}

POST   /api/v1/agents/{agent_id}/validate
POST   /api/v1/agents/{agent_id}/publish
GET    /api/v1/agents/{agent_id}/versions
POST   /api/v1/agents/{agent_id}/rollback
```

Ví dụ Conversation APIs:

```text
POST /api/v1/conversations
GET  /api/v1/conversations/{conversation_id}
POST /api/v1/conversations/{conversation_id}/messages
GET  /api/v1/conversations/{conversation_id}/messages
POST /api/v1/runs/{run_id}/cancel
POST /api/v1/approvals/{approval_id}/approve
POST /api/v1/approvals/{approval_id}/reject
```

Streaming có thể sử dụng Server-Sent Events trong giai đoạn đầu.

WebSocket có thể được bổ sung cho realtime use cases khi cần.

API contracts cần có:

- Typed request/response.
- Standard error format.
- Authentication requirements.
- Authorization requirements.
- Pagination.
- Filtering.
- Idempotency đối với các action quan trọng.
- OpenAPI documentation.

---

## 16. Runtime Event System

Agent Runtime cần phát ra structured events.

Các event types dự kiến:

```text
run.started
run.completed
run.failed
run.cancelled

message.started
message.delta
message.completed

model.started
model.completed
model.failed

tool.started
tool.completed
tool.failed

retrieval.started
retrieval.completed

workflow.node.started
workflow.node.completed
workflow.node.failed

approval.requested
approval.approved
approval.rejected

conversation.state.updated
agent.handoff
```

Mỗi event cần có:

- Event ID.
- Event type.
- Timestamp.
- Run ID.
- Conversation ID.
- Agent version ID.
- Sequence number.
- Payload phù hợp.
- Trace correlation ID nếu có.

Event system được sử dụng cho streaming, debugging, observability và execution tracking.

Không đưa secrets, raw credentials hoặc private reasoning vào events.

---

## 17. Non-Functional Requirements

### 17.1. Security

- Authentication và authorization.
- Workspace isolation.
- Secure secret management.
- Input validation.
- Output validation.
- SQL injection prevention.
- SSRF prevention đối với HTTP tools.
- Safe file upload.
- Path traversal prevention.
- Prompt injection mitigation.
- Least privilege.
- Audit logging.
- Sensitive data redaction.

### 17.2. Reliability

- Graceful error handling.
- Explicit timeout.
- Retry với backoff phù hợp.
- Idempotent side effects.
- Workflow checkpointing.
- Recoverable execution.
- Cancellation support.
- Database transaction consistency.

### 17.3. Maintainability

- Clear module boundaries.
- Typed interfaces.
- Consistent naming conventions.
- Automated testing.
- Documentation.
- Architecture Decision Records.
- Dependency management.
- Small and reviewable changes.

### 17.4. Extensibility

Có thể bổ sung:

- LLM provider mới.
- Tool executor mới.
- Workflow node mới.
- Memory strategy mới.
- Retrieval strategy mới.
- Evaluator mới.
- Execution mode mới.

Việc bổ sung component mới không nên yêu cầu sửa nhiều module không liên quan.

### 17.5. Performance

- Streaming response.
- Efficient context assembly.
- Async I/O.
- Background processing khi phù hợp.
- Database indexing.
- Pagination.
- Connection pooling.
- Resource limits.

Các performance targets cần được xác định theo feature và đo bằng benchmark thực tế.

Không đưa ra SLA thiếu cơ sở.

### 17.6. Portability

- Local development trên Ubuntu/Linux.
- Docker-based development environment.
- Self-hosted deployment.
- Environment-based configuration.
- Agent import/export.
- Provider-independent Agent Definition trong phạm vi có thể.

---

## 18. Testing Strategy

### 18.1. Unit Testing

Kiểm thử:

- Agent schema.
- Configuration validation.
- Context assembly.
- Workflow conditions.
- Slot validation.
- Policy enforcement.
- Tool argument validation.
- Memory strategies.
- Runtime state transitions.

### 18.2. Integration Testing

Kiểm thử:

- Database repositories.
- Agent persistence.
- LLM provider adapters.
- Tool execution.
- Workflow execution.
- RAG pipeline.
- MCP integration.
- Streaming API.
- Authentication và authorization.

### 18.3. Contract Testing

- API contracts.
- Tool schemas.
- Agent Definition schemas.
- Runtime event schemas.
- Provider interfaces.

### 18.4. End-to-End Testing

- Create Agent.
- Configure Agent.
- Test Agent.
- Publish Agent.
- Start conversation.
- Execute tools.
- Approve action.
- Complete workflow.
- View traces.
- Run evaluation.
- Rollback version.

### 18.5. AI Behavioral Testing

AI behavioral testing phải tách biệt với software testing thông thường.

Ví dụ:

```gherkin
Feature: Refund conversation

Scenario: Missing order ID
  Given the user requests a refund
  And the order ID is unknown
  When the agent receives the request
  Then the agent asks for the order ID
  And does not execute the refund tool

Scenario: User approval is required
  Given the order is eligible for refund
  And all required information is available
  When the user has not confirmed the refund
  Then the agent requests confirmation
  And does not execute the refund tool

Scenario: Refund tool fails
  Given the user has approved the refund
  When the refund tool returns an error
  Then the agent reports the failure
  And does not claim the refund succeeded
```

Cần có mock LLM provider để kiểm thử deterministic mà không phụ thuộc API bên ngoài.

Live model evaluations phải được quản lý riêng để kiểm soát chi phí và tính không xác định.

---

## 19. Development Methodology — GitHub Spec Kit

Dự án bắt buộc sử dụng Spec-Driven Development với GitHub Spec Kit.

Official repository:

https://github.com/github/spec-kit

Official documentation:

https://github.github.io/spec-kit/

Cần kiểm tra phiên bản Spec Kit và integration dành cho Claude Code trước khi khởi tạo.

Không tự suy đoán các command hoặc cấu trúc file nếu phiên bản hiện tại đã thay đổi.

### 19.1. Development Principles

Không bắt đầu implementation chỉ dựa trên một prompt chung chung.

Mỗi feature cần có:

- Feature specification.
- User stories.
- Functional requirements.
- Non-functional requirements phù hợp.
- Acceptance criteria.
- Technical plan.
- Implementation tasks.
- Testing strategy.
- Verification results.

Các tài liệu được quản lý trong repository.

### 19.2. Project Constitution

Project Constitution cần xác định các nguyên tắc bắt buộc về:

- Architecture.
- Code quality.
- Security.
- Testing.
- Agent Definition.
- Configuration-driven design.
- API design.
- Data isolation.
- Dependency management.
- Documentation.
- AI evaluation.
- Observability.
- Scope control.

Constitution là tài liệu quy định nguyên tắc, không phải nơi lưu toàn bộ PRD hoặc chi tiết implementation.

### 19.3. Feature Development Workflow

Quy trình chuẩn:

1. Specify.
2. Clarify.
3. Plan.
4. Checklist.
5. Tasks.
6. Analyze.
7. Implement.
8. Verify.
9. Review.

Sử dụng các command tương ứng được hỗ trợ bởi phiên bản Spec Kit hiện tại.

Feature specification mô tả WHAT và WHY.

Technical plan mô tả HOW.

Tasks mô tả các bước implementation.

Verification phải dựa trên test results và acceptance criteria thực tế.

### 19.4. Documentation Hierarchy

- PROJECT_BRIEF.md: Tổng quan và định hướng dự án.
- Product Vision: Tầm nhìn sản phẩm.
- PRD: Yêu cầu sản phẩm.
- Roadmap: Thứ tự phát triển.
- Constitution: Nguyên tắc bắt buộc.
- Feature Spec: Đặc tả từng feature.
- Technical Plan: Thiết kế kỹ thuật từng feature.
- Tasks: Danh sách implementation tasks.
- ADR: Lịch sử quyết định kiến trúc.
- API Contracts: Hợp đồng giao tiếp.
- Agent Definition: Cấu hình runtime của Agent.

Cần phân biệt Development Specification và Agent Definition.

Development Specification phục vụ AI Coding Agent xây dựng platform.

Agent Definition phục vụ Agent Runtime thực thi các Conversational AI Agent.

### 19.5. Context Engineering for Coding Agents

Sử dụng AGENTS.md làm tài liệu hướng dẫn chung cho Coding Agents.

CLAUDE.md chứa các hướng dẫn cần thiết dành riêng cho Claude Code và tham chiếu đến tài liệu chung.

Tránh sao chép cùng một nội dung vào nhiều file.

Coding Agent cần đọc đúng context theo phạm vi feature:

- Constitution.
- Relevant feature specification.
- Technical plan.
- Relevant ADRs.
- Existing implementation.
- Relevant tests.
- API contracts.

Không đưa toàn bộ repository documentation vào context nếu không cần thiết.

---

## 20. Development Roadmap

### Phase 0 — Product and Development Foundation

- Hoàn thiện Product Vision.
- Hoàn thiện PRD.
- Xác định product scope.
- Xác định MVP.
- Xây dựng Project Constitution.
- Khởi tạo GitHub Spec Kit.
- Thiết lập repository.
- Xác định development workflow.
- Xác định architecture principles.
- Thiết lập coding agent instructions.

### Phase 1 — Platform Foundation

- Monorepo foundation.
- Backend skeleton.
- Frontend skeleton.
- Environment configuration.
- PostgreSQL setup.
- Database migration.
- Health check.
- Logging foundation.
- Testing foundation.
- CI pipeline.
- Local development environment.

### Phase 2 — Agent Core

- Agent Definition Schema.
- Agent Package Loader.
- Agent Validator.
- Component Registry.
- Model Provider Interface.
- LLM Gateway.
- Tool Registry.
- Agent Factory.
- Basic Agent Runtime.
- Runtime events.
- Mock LLM provider.

Mục tiêu: Có thể load một Agent từ YAML và thực thi hội thoại bằng CLI hoặc API.

### Phase 3 — Agent Management and Conversation

- Authentication.
- Workspace.
- Agent CRUD.
- Agent versioning.
- Draft và publish.
- Conversation persistence.
- Multi-turn conversation.
- Streaming.
- Context Builder.
- Prompt Engine.
- Basic Playground.

Mục tiêu: Có thể tạo Agent trên giao diện, publish và hội thoại với Agent.

### Phase 4 — Knowledge, Memory and Tools

- Knowledge base.
- Document ingestion.
- Embeddings.
- Retrieval.
- RAG.
- Short-term memory.
- Long-term memory.
- Tool calling.
- Tool policies.
- Human approval.
- MCP integration.

Mục tiêu: Customer Support Agent có thể truy xuất tài liệu và sử dụng external tools.

### Phase 5 — Conversational AI Design

- Intent definitions.
- Entity definitions.
- Slot filling.
- Dialogue state.
- Conversation policies.
- Fallback strategies.
- Conversation repair.
- Workflow Engine.
- Workflow checkpointing.
- Hybrid execution mode.

Mục tiêu: Customer Support Agent hoàn thành quy trình nghiệp vụ nhiều lượt với state và policy rõ ràng.

### Phase 6 — Visual Design and Advanced Orchestration

- Visual Agent Editor.
- Visual Flow Builder.
- Workflow debugging.
- Multi-agent routing.
- Supervisor Agent.
- Agent delegation.
- Agent handoff.
- Agent-as-a-tool.

### Phase 7 — Evaluation and Production Quality

- Evaluation datasets.
- Scenario testing.
- Deterministic evaluators.
- LLM-as-a-Judge.
- Regression testing.
- Guardrails nâng cao.
- Observability integration.
- Conversation analytics.
- Cost tracking.
- Performance optimization.

Các test và security controls cơ bản phải được triển khai từ những phase trước, không chờ đến Phase 7.

### Phase 8 — Deployment and Advanced Features

- Agent deployment management.
- Public API.
- API keys.
- Embeddable chat widget.
- Deployment versioning.
- Rollback.
- SDK.
- Voice Agent.
- GitOps integration.
- Production deployment documentation.

Roadmap có thể được điều chỉnh theo dependency analysis và kết quả thực tế.

Không coi toàn bộ roadmap là MVP.

---

## 21. MVP Scope

MVP cần đủ nhỏ để có thể hoàn thành nhưng đủ lớn để chứng minh kiến trúc cốt lõi.

### MVP Must Have

- Agent Definition Schema.
- YAML/JSON import.
- Agent validation.
- Agent Factory.
- Shared Agent Runtime.
- Một real LLM provider và một mock provider.
- Agent management.
- Basic authentication và workspace isolation.
- Agent draft/version/publish.
- Multi-turn conversation.
- Conversation persistence.
- Streaming.
- Basic context management.
- Basic short-term memory.
- Basic RAG.
- Tool calling.
- Tool approval.
- Basic workflow execution.
- Basic Playground.
- Structured execution traces.
- Basic evaluation scenarios.
- Customer Support Agent reference implementation.
- Docker-based local development.
- Automated tests và CI.

### MVP Should Not Include

- Full-featured visual workflow editor.
- Complex multi-agent orchestration.
- Realtime voice.
- Agent marketplace.
- Enterprise SSO.
- Distributed microservices.
- Kubernetes.
- Billing system.
- Large-scale distributed execution.
- Arbitrary user code execution.

Các tính năng này được xem xét sau khi core architecture đã được kiểm chứng.

### MVP Success Criteria

MVP được coi là thành công khi:

1. Có thể tạo hai Agent khác nhau mà không sửa Agent Runtime.
2. Agent có thể được import từ YAML và export trở lại.
3. Agent Definition không hợp lệ bị từ chối với lỗi rõ ràng.
4. Agent có thể hội thoại nhiều lượt và duy trì context.
5. Agent có thể truy xuất knowledge base và cung cấp nguồn.
6. Agent có thể gọi registered tools.
7. Tool có side effect quan trọng không được thực thi khi chưa được xác nhận.
8. Workflow có thể pause và resume.
9. Agent có thể được publish và rollback.
10. Agent Run có execution trace đủ để debug.
11. Các conversation scenarios quan trọng có thể được kiểm thử tự động.
12. Workspace data không bị truy cập chéo trái phép.
13. Project có thể được chạy local theo tài liệu hướng dẫn.

---

## 22. Project Constitution — Proposed Principles

Các nguyên tắc dưới đây là đầu vào để tạo Constitution chính thức bằng Spec Kit.

### Principle I — Specification First

Mọi feature có phạm vi đáng kể phải được đặc tả và có acceptance criteria trước khi implementation.

### Principle II — Configuration-Driven Agents

Không hardcode business behavior của từng Agent vào shared runtime.

### Principle III — Shared and Extensible Runtime

Mọi Agent sử dụng chung các runtime components có thể tái sử dụng.

### Principle IV — Explicit Contracts

Agent schemas, tools, workflows, APIs và runtime events phải có contract rõ ràng.

### Principle V — Security by Design

Security và permission enforcement phải được thực thi ở backend, không chỉ dựa vào prompt.

### Principle VI — Human Control

Các action quan trọng có side effect phải hỗ trợ human approval và auditability.

### Principle VII — Testable Behavior

Mỗi feature cần có software tests và AI behavioral tests phù hợp.

### Principle VIII — Observable Execution

Các Agent Run phải có structured events và traces đủ để debug hành vi.

### Principle IX — Provider Independence

Business logic không phụ thuộc trực tiếp vào một LLM provider hoặc Agent framework cụ thể.

### Principle X — Simplicity First

Ưu tiên giải pháp đơn giản nhất đáp ứng yêu cầu hiện tại.

Không premature optimization, premature abstraction hoặc unnecessary infrastructure.

### Principle XI — Immutable Published Versions

Published Agent Definitions phải bất biến và có khả năng rollback.

### Principle XII — Documentation Consistency

Source code, specifications, tests và documentation phải được duy trì nhất quán.

---

## 23. Reference Projects

Tham khảo các open-source projects sau để nghiên cứu kiến trúc và design patterns:

- GitHub Spec Kit: https://github.com/github/spec-kit
- Dify: https://github.com/langgenius/dify
- Flowise: https://github.com/FlowiseAI/Flowise
- LangGraph: https://github.com/langchain-ai/langgraph
- LiteLLM: https://github.com/BerriAI/litellm
- RAGFlow: https://github.com/infiniflow/ragflow
- Langfuse: https://github.com/langfuse/langfuse
- DeepEval: https://github.com/confident-ai/deepeval
- MCP Python SDK: https://github.com/modelcontextprotocol/python-sdk
- LiveKit Agents: https://github.com/livekit/agents

Các repository này chỉ là nguồn tham khảo.

Không sao chép toàn bộ kiến trúc hoặc ghép các project lại một cách thiếu kiểm soát.

Cần kiểm tra license trước khi tái sử dụng source code.

---

## 24. Instructions for Claude Code

Bạn sẽ đóng vai trò là Senior Software Architect, AI Engineer, Conversational AI Architect và AI Coding Agent hỗ trợ phát triển dự án Agent Studio.

Người dùng là Product Owner và người quyết định các vấn đề quan trọng của dự án.

### 24.1. Working Rules

- Đọc PROJECT_BRIEF.md trước khi đưa ra quyết định.
- Kiểm tra repository hiện tại trước khi tạo hoặc sửa file.
- Sử dụng GitHub Spec Kit làm development methodology.
- Không triển khai toàn bộ dự án trong một lần.
- Không tự ý thay đổi product scope.
- Không tự ý thêm tính năng không có trong specification.
- Không tự ý thay đổi technology stack đã được phê duyệt.
- Không thêm dependency không cần thiết.
- Không tạo abstraction chỉ để áp dụng design pattern.
- Không hardcode API keys hoặc credentials.
- Không bỏ qua security để tăng tốc implementation.
- Không xóa hoặc sửa các tests chỉ để làm CI pass.
- Không đánh dấu task hoàn thành nếu chưa verification.
- Không tuyên bố test thành công nếu chưa thực sự chạy test.
- Không giả định một API hoặc library có chức năng chưa được kiểm chứng.
- Không tạo fake implementation rồi mô tả là production-ready.
- Không sửa các module ngoài phạm vi feature nếu không cần thiết.
- Ghi lại các quyết định kiến trúc quan trọng bằng ADR.
- Ưu tiên thay đổi nhỏ, rõ ràng và có thể review.

### 24.2. Communication Rules

Khi làm việc với Product Owner:

- Trao đổi bằng tiếng Việt.
- Source code, identifiers và technical contracts sử dụng tiếng Anh.
- Giải thích các quyết định kiến trúc quan trọng.
- Trình bày trade-offs khi có nhiều phương án.
- Phân biệt requirement, assumption và recommendation.
- Chủ động phát hiện mâu thuẫn trong specification.
- Hỏi clarification khi thông tin thiếu có ảnh hưởng đáng kể.
- Không hỏi những câu không cần thiết nếu có thể sử dụng một default an toàn và ghi rõ assumption.
- Báo cáo blockers và limitations.
- Đề xuất giải pháp thay thế khi yêu cầu không khả thi.

### 24.3. Feature Implementation Rules

Trước khi implementation một feature:

1. Đọc Constitution.
2. Đọc Feature Specification.
3. Đọc Technical Plan.
4. Đọc Tasks.
5. Kiểm tra codebase liên quan.
6. Kiểm tra dependencies và contracts.
7. Xác định acceptance criteria.
8. Xác định test strategy.

Trong quá trình implementation:

- Thực hiện theo thứ tự dependency.
- Giữ module boundaries.
- Viết tests phù hợp.
- Validate error cases.
- Kiểm tra security implications.
- Cập nhật task status dựa trên kết quả thực tế.

Sau implementation:

- Chạy relevant tests.
- Chạy linting và type checking.
- Đối chiếu acceptance criteria.
- Kiểm tra regression.
- Cập nhật documentation.
- Báo cáo các task chưa hoàn thành.
- Báo cáo technical debt.
- Trình bày các quyết định khác với plan ban đầu.

### 24.4. Definition of Done

Một feature chỉ được coi là hoàn thành khi:

- Functional requirements được đáp ứng.
- Acceptance criteria được kiểm chứng.
- Tests liên quan được chạy và đạt yêu cầu.
- Error cases được xử lý.
- Security requirements được đáp ứng.
- Documentation được cập nhật.
- Không có regression nghiêm trọng đã biết.
- Các limitations được ghi nhận.
- Implementation phù hợp với Constitution.

---

## 25. Initial Assignment

Đây là yêu cầu đầu tiên dành cho Claude Code.

**Chưa bắt đầu viết application source code.**

Hãy thực hiện các công việc sau:

### Step 1 — Understand the Project

Đọc toàn bộ PROJECT_BRIEF.md.

Tóm tắt lại:

- Product vision.
- Target users.
- Core architecture.
- Agent Definition philosophy.
- Core runtime responsibilities.
- MVP scope.
- Long-term scope.

Xác định các yêu cầu mâu thuẫn, các assumption và các vấn đề chưa được quyết định.

### Step 2 — Inspect Development Environment

Kiểm tra:

- Operating system.
- Existing repository.
- Git.
- Python.
- Node.js.
- uv.
- pnpm.
- Docker.
- GitHub Spec Kit.
- Claude Code integration.

Không cài đặt hoặc thay đổi system-level configuration nếu chưa được người dùng cho phép.

### Step 3 — Review GitHub Spec Kit

Kiểm tra official documentation của phiên bản hiện tại.

Xác định:

- Cách khởi tạo Spec Kit cho Claude Code.
- Các commands được hỗ trợ.
- Các templates.
- Constitution workflow.
- Feature specification workflow.
- Technical planning workflow.
- Task generation workflow.
- Verification workflow.

### Step 4 — Product Planning

Đề xuất nội dung và cấu trúc cho:

- docs/product/vision.md
- docs/product/prd.md
- docs/product/roadmap.md
- docs/architecture/overview.md

Không lặp lại nguyên văn toàn bộ PROJECT_BRIEF.md trong từng tài liệu.

Phân bổ thông tin theo đúng trách nhiệm của từng tài liệu.

### Step 5 — Architecture Review

Review các quyết định kiến trúc được đề xuất.

Đặc biệt tập trung vào:

- Configuration-driven architecture.
- Agent Definition Schema.
- Agent Runtime.
- Agent versioning.
- Workflow execution.
- Conversation state.
- Tool execution.
- Module boundaries.
- Database ownership.
- Technology stack.
- Security.
- Testing.

Xác định những quyết định cần ADR.

### Step 6 — Constitution

Sử dụng workflow của GitHub Spec Kit để đề xuất Project Constitution.

Constitution cần ngắn gọn, rõ ràng, có khả năng áp dụng và kiểm chứng.

Không biến Constitution thành một tài liệu PRD dài.

### Step 7 — Feature Breakdown

Phân rã roadmap thành các feature có dependency rõ ràng.

Mỗi feature cần có:

- Feature ID.
- Feature name.
- Objective.
- Scope.
- Dependencies.
- Expected deliverables.
- Acceptance criteria ở mức tổng quan.

Ưu tiên các feature tạo ra vertical slice có thể chạy và kiểm thử được.

### Step 8 — Propose the First Feature

Đề xuất feature đầu tiên phù hợp nhất để bắt đầu.

Phân tích:

- Vì sao feature này cần thực hiện trước.
- Scope.
- Out of scope.
- Dependencies.
- Risks.
- Expected outcome.
- Acceptance criteria.

Chờ Product Owner review và phê duyệt trước khi chuyển sang implementation.

---

## 26. Final Project Goal

Mục tiêu cuối cùng của Agent Studio không chỉ là tạo ra một ứng dụng AI Agent có nhiều tính năng.

Mục tiêu là xây dựng một nền tảng có kiến trúc đủ tốt để:

- Tạo nhiều loại Conversational AI Agent.
- Định nghĩa Agent bằng cấu hình.
- Thiết kế hội thoại có kiểm soát.
- Tích hợp AI capabilities một cách nhất quán.
- Kiểm thử và đánh giá hành vi Agent.
- Quản lý phiên bản.
- Triển khai và giám sát Agent.
- Mở rộng platform bằng code.
- Duy trì chất lượng khi sử dụng AI Coding Agents để phát triển phần mềm.

Toàn bộ dự án phải được xây dựng theo hướng Spec-Driven Development, có thể kiểm chứng, dễ bảo trì và phát triển từng bước.

Không đánh đổi kiến trúc, security và khả năng kiểm thử chỉ để hoàn thành nhanh nhiều tính năng.

**Build incrementally. Specify before implementing. Verify before declaring completion.**