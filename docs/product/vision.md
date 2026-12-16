# Agent Studio — Product Vision

> Trạng thái: Draft v0.1 · Chủ sở hữu: Product Owner · Nguồn gốc: `PROJECT_BRIEF.md` §1–3

## 1. Vấn đề

Đội ngũ xây dựng AI Agent hiện nay thường gặp các vấn đề sau:

- **Mỗi Agent một codebase.** Prompt, workflow, tools và business logic gắn chặt vào nhau, nên muốn đổi hành vi thì phải sửa code.
- **Khó kiểm soát hội thoại** khi Agent phức tạp dần: slot, xác nhận, sửa sai, chuyển người thật.
- **Thiếu vòng đời phần mềm.** Không có versioning, testing, rollback hay đánh giá có hệ thống.
- **Khó debug.** Không biết vì sao Agent trả lời sai hoặc gọi sai tool.
- **Designer phụ thuộc developer** cho mọi thay đổi nhỏ.

## 2. Tầm nhìn

> **Tách định nghĩa Agent khỏi cơ chế thực thi Agent.**

Agent là *dữ liệu khai báo* (Agent Definition), được thực thi bởi *một runtime dùng chung*. Mọi Agent đi qua cùng một vòng đời:

**Design → Configure → Validate → Test → Evaluate → Publish → Monitor → Improve**

## 3. Định vị

Agent Studio là **nền tảng phát triển Conversational AI Agent**, đặc biệt chú trọng **Conversational AI Design có kiểm soát**: workflow nghiệp vụ kết hợp với khả năng suy luận của LLM (hybrid).

Agent Studio *không phải* chatbot, RAG app, prompt manager hay công cụ workflow automation đơn thuần. Dự án tham khảo Dify, Voiceflow, Botpress, Flowise, LangGraph nhưng không sao chép.

## 4. Người dùng mục tiêu

| Persona | Cần gì từ sản phẩm |
|---|---|
| Conversational AI Designer | Thiết kế persona, intent, slot, policy, repair, test scenarios mà không phải sửa backend |
| AI Engineer | Tích hợp model, context, memory, RAG, tools, guardrails, evaluation |
| Software Developer | Mở rộng platform bằng code: custom tools, nodes, provider adapters, MCP |
| PM / Business Owner | Quản lý version, theo dõi chất lượng và hiệu quả |

## 5. Nguyên tắc sản phẩm

1. **Configuration first, code khi cần mở rộng năng lực.**
2. **Controllable by default.** Hành động có side effect cần con người xác nhận, và guardrails được thực thi ở runtime chứ không chỉ nằm trong prompt.
3. **Observable.** Mọi lượt chạy đều có trace đủ để debug.
4. **Testable.** Hành vi hội thoại được kiểm thử tự động như phần mềm.
5. **Provider-independent.** Không khóa vào một LLM provider hay một agent framework.
6. **Self-hosted, open-source.**

## 6. Thành công trông như thế nào

- **Ngắn hạn (MVP):** Chứng minh kiến trúc. Hai Agent khác nhau chạy trên cùng một runtime mà không sửa code runtime. Customer Support Agent hoàn thành quy trình hoàn tiền có kiểm soát, và các kịch bản hội thoại quan trọng được kiểm thử tự động (chi tiết trong `prd.md` §MVP Success Criteria).
- **Dài hạn:** Designer tự xây và cải thiện Agent bằng visual tools. Platform hỗ trợ multi-agent, MCP và deployment đầy đủ.

## 7. Mục tiêu học tập (bối cảnh dự án)

Dự án đồng thời là phương tiện thực hành toàn bộ vòng đời sản phẩm AI: Conversational AI Design, Agent Architecture, Context Engineering, RAG, Tool Calling/MCP, Evaluation, Observability và Spec-Driven Development với AI coding agents. Vì vậy, khi phải chọn, chất lượng kiến trúc và khả năng kiểm chứng được ưu tiên hơn số lượng tính năng.
