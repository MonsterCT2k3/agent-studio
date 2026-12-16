# Feature Specification: Agent Definition Schema & Validation

**Feature Branch**: `001-agent-definition-schema`

**Created**: 2026-12-16

**Status**: Approved (2026-12-16, Product Owner — assumptions accepted, clarify skipped)

**Input**: User description: "F001 — Agent Definition Schema & Validation: define the central `agentstudio/v1` contract and a safe path from an Agent Package (authoring files) to a canonical, self-contained Agent Definition, with clear validation errors, a machine-readable schema, and a command-line tool to validate, normalize, and export the schema." (see `docs/product/roadmap.md` F001, ADR-0004)

**Related**: PRD FR-DEF-001…004, FR-CAD-001 · ADR-0004, ADR-0005 · Constitution II, III, IV, VI

## Bối cảnh

Agent Definition là hợp đồng trung tâm của platform: mọi kênh tạo Agent (file, UI, API) đều quy về
nó, và runtime chỉ nhận nó. Feature này tạo ra **phiên bản đầu tiên của hợp đồng** cùng đường đi an
toàn từ một **Agent Package** (thư mục do người viết soạn, có tham chiếu file) tới một **Agent
Definition** đã chuẩn hóa, không còn phụ thuộc file bên ngoài.

Phạm vi schema trong feature này được giữ ở **tập con tối thiểu** đủ cho runtime đầu tiên (F002):
metadata, execution mode, model configuration, persona, system instructions, short-term memory và
runtime limits. Các phần khác (tools, knowledge, workflow, conversation design, guardrails,
evaluation…) sẽ được bổ sung bởi các feature tương ứng.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Validate an Agent Package and get actionable errors (Priority: P1)

Một Conversational AI Designer hoặc Developer soạn một Agent Package (file cấu hình chính cùng file
prompt) và chạy lệnh kiểm tra. Họ nhận kết quả hợp lệ/không hợp lệ; nếu không hợp lệ, họ thấy
**toàn bộ** lỗi trong một lần chạy, mỗi lỗi chỉ rõ file, vị trí trường, mã lỗi và thông điệp đủ để
tự sửa.

**Why this priority**: Đây là giá trị cốt lõi của "Agent as Code": phát hiện cấu hình sai trước khi
chạy. Mọi feature sau (runtime, import, publish) đều dựa vào bước kiểm tra này.

**Independent Test**: Chạy lệnh validate trên example package hợp lệ (kết quả: hợp lệ) và trên một
bộ package lỗi có chủ đích (kết quả: không hợp lệ, đúng mã lỗi và vị trí).

**Acceptance Scenarios**:

1. **Given** một package hợp lệ, **When** người dùng chạy validate, **Then** hệ thống báo hợp lệ và
   kết thúc với trạng thái thành công.
2. **Given** một package thiếu trường bắt buộc (ví dụ thiếu model), **When** chạy validate,
   **Then** hệ thống báo lỗi với mã "thiếu trường", vị trí trường đầy đủ và trạng thái thất bại.
3. **Given** một package có nhiều lỗi độc lập (sai kiểu, giá trị ngoài miền, file tham chiếu không
   tồn tại), **When** chạy validate, **Then** tất cả lỗi được liệt kê trong cùng một lần chạy.
4. **Given** một package khai báo phiên bản schema không được hỗ trợ, **When** chạy validate,
   **Then** hệ thống từ chối với mã lỗi riêng cho "phiên bản không hỗ trợ" và nêu phiên bản được hỗ
   trợ.
5. **Given** một package dùng một section chưa được hỗ trợ trong phiên bản này (ví dụ tools), **When**
   chạy validate, **Then** hệ thống từ chối với mã lỗi "chưa hỗ trợ" thay vì bỏ qua âm thầm.
6. **Given** người dùng yêu cầu kết quả dạng máy đọc được, **When** chạy validate, **Then** kết quả
   (hợp lệ/lỗi) được xuất ở định dạng có cấu trúc để công cụ khác (CI, editor) xử lý.

---

### User Story 2 - Packages cannot read or execute anything outside themselves (Priority: P2)

Một người vận hành platform cần bảo đảm rằng việc nạp một Agent Package do người khác cung cấp
không thể đọc file ngoài package, không thể làm cạn tài nguyên và không thể thực thi code.

**Why this priority**: Import package là một bề mặt tấn công (Constitution IV). Phải đúng ngay từ
contract đầu tiên vì mọi đường import sau này dùng lại cùng loader.

**Independent Test**: Chạy validate trên bộ package độc hại có chủ đích; mọi trường hợp bị từ chối
với lỗi bảo mật rõ ràng và không có nội dung ngoài package nào xuất hiện trong output.

**Acceptance Scenarios**:

1. **Given** package tham chiếu file bằng đường dẫn thoát ra ngoài (`../`, đường dẫn tuyệt đối),
   **When** nạp package, **Then** bị từ chối với mã lỗi "đường dẫn không an toàn" và không đọc file
   đó.
2. **Given** package chứa liên kết tượng trưng trỏ ra ngoài thư mục package, **When** nạp package,
   **Then** bị từ chối.
3. **Given** một file vượt giới hạn kích thước, hoặc tổng package vượt giới hạn, hoặc loại file không
   được phép, **When** nạp package, **Then** bị từ chối với mã lỗi tương ứng.
4. **Given** file cấu hình chứa cấu trúc nhằm khai thác bộ phân tích (ví dụ tag thực thi đối tượng,
   alias bùng nổ), **When** nạp package, **Then** bị từ chối và không có code nào được thực thi.

---

### User Story 3 - Normalize a package into a self-contained Agent Definition (Priority: P3)

Developer cần chuyển package thành Agent Definition chuẩn hóa: mọi tham chiếu file được thay bằng
nội dung, giá trị mặc định được điền, không còn đường dẫn file. Đây là dạng duy nhất mà runtime
(F002) và việc lưu version (F008) sử dụng.

**Why this priority**: Cần thiết cho feature kế tiếp, nhưng chỉ có nghĩa sau khi validate (P1) và
loader an toàn (P2) đã đúng.

**Independent Test**: Normalize example package và so sánh với kết quả mong đợi đã được duyệt
(golden output).

**Acceptance Scenarios**:

1. **Given** package hợp lệ có system instructions nằm trong file riêng, **When** normalize,
   **Then** output chứa nội dung instructions trực tiếp và không chứa bất kỳ đường dẫn file nào.
2. **Given** package bỏ trống các trường tùy chọn, **When** normalize, **Then** output chứa giá trị
   mặc định đã được ghi trong tài liệu schema.
3. **Given** cùng một package, **When** normalize hai lần, **Then** hai output giống hệt nhau từng
   byte.
4. **Given** một Agent Definition đã được normalize, **When** validate/normalize lại chính nó,
   **Then** kết quả hợp lệ và output không đổi.
5. **Given** package không hợp lệ, **When** normalize, **Then** không có output nào được tạo và các
   lỗi được báo như ở User Story 1.

---

### User Story 4 - Machine-readable schema for authoring tools (Priority: P4)

Người soạn Agent muốn editor gợi ý và kiểm tra trường khi viết cấu hình; các công cụ bên ngoài (CI,
UI sau này) cần mô tả chính thức của định dạng.

**Why this priority**: Tăng trải nghiệm soạn thảo và là contract cho frontend sau này, nhưng không
chặn các feature runtime.

**Independent Test**: Xuất schema document; dùng một validator độc lập kiểm tra example package
hợp lệ theo schema đó; quy trình kiểm tra tự động phát hiện khi schema document lệch với định dạng
thực tế.

**Acceptance Scenarios**:

1. **Given** người dùng yêu cầu xuất schema, **When** chạy lệnh, **Then** nhận được schema document
   máy đọc được theo chuẩn phổ biến, có mô tả cho từng trường.
2. **Given** định dạng Agent Definition thay đổi nhưng schema document đã lưu trong repository chưa
   được cập nhật, **When** quy trình kiểm tra tự động chạy, **Then** kiểm tra thất bại.

---

### Edge Cases

- File cấu hình chính rỗng, không phải object, hoặc không phân tích được → lỗi cú pháp kèm vị trí
  (dòng/cột) khi có thể.
- Package có cả `agent.yaml` và `agent.json` → từ chối vì mơ hồ.
- Không tìm thấy file cấu hình chính → lỗi rõ ràng.
- File không phải UTF-8 → lỗi mã hóa.
- Trường không xác định (lỗi chính tả như `temprature`) → từ chối với mã "trường không xác định",
  kèm gợi ý tên gần đúng nếu có.
- Trùng khóa trong cùng một object YAML → từ chối thay vì lấy giá trị sau cùng.
- Giá trị số ngoài miền (temperature âm, giới hạn bằng 0) → lỗi "ngoài miền" nêu miền hợp lệ.
- `slug` sai định dạng (khoảng trắng, chữ hoa, ký tự đặc biệt) → lỗi định dạng.
- File instructions tồn tại nhưng rỗng → lỗi.
- Đường dẫn trỏ tới thư mục thay vì file → lỗi.
- Khai báo tên model cụ thể bất kỳ → được chấp nhận như một chuỗi; schema không giới hạn danh sách
  model hay provider cố định.

## Requirements *(mandatory)*

### Functional Requirements

**Contract**

- **FR-001**: Hệ thống MUST định nghĩa định dạng Agent Definition phiên bản `agentstudio/v1`, loại
  `Agent`, gồm: metadata (slug, tên, mô tả, nhãn tùy chọn, version tham khảo), execution mode, model
  configuration (provider identifier, model name, tham số sinh như temperature và giới hạn output),
  persona (role, tone, language, communication style, behavioral boundaries), system instructions,
  short-term memory (bật/tắt, số message tối đa) và runtime limits (số vòng lặp tối đa, thời gian tối
  đa).
- **FR-002**: Hệ thống MUST phân biệt hai dạng: Agent Package (cho phép tham chiếu file tương đối cho
  system instructions) và Agent Definition (mọi nội dung inline, không chứa đường dẫn file).
- **FR-003**: Hệ thống MUST từ chối các trường không xác định ở mọi cấp.
- **FR-004**: Hệ thống MUST từ chối các section thuộc phạm vi feature tương lai (tools, knowledge,
  workflow, conversation, guardrails, evaluation, observability, deployment, long-term memory) với
  mã lỗi "chưa hỗ trợ trong phiên bản này".
- **FR-005**: Execution mode MUST nhận các giá trị `autonomous`, `workflow`, `hybrid` theo contract;
  trong phiên bản này chỉ `autonomous` được chấp nhận, các giá trị khác bị từ chối với mã "chưa hỗ
  trợ" vì phụ thuộc vào các section chưa có.
- **FR-006**: Provider và model MUST là chuỗi định danh tự do theo định dạng hợp lệ; schema MUST NOT
  chứa danh sách model hoặc provider cố định.
- **FR-007**: `version` trong metadata MUST chỉ mang tính tham khảo và được ghi rõ trong tài liệu
  schema là không điều khiển versioning của platform (ADR-0005).

**Loading & safety**

- **FR-008**: Hệ thống MUST nạp package từ một thư mục chứa đúng một file cấu hình chính
  (`agent.yaml`, `agent.yml` hoặc `agent.json`).
- **FR-009**: Hệ thống MUST chỉ phân giải các tham chiếu file nằm bên trong thư mục package sau khi
  đã chuẩn hóa đường dẫn; MUST từ chối đường dẫn tuyệt đối, đường dẫn thoát ra ngoài và liên kết
  tượng trưng trỏ ra ngoài.
- **FR-010**: Hệ thống MUST áp dụng giới hạn kích thước cho từng file và cho tổng package, giới hạn
  số file được đọc, và chỉ chấp nhận các loại file văn bản được phép (cấu hình và prompt).
- **FR-011**: Hệ thống MUST phân tích file cấu hình ở chế độ an toàn: không khởi tạo đối tượng tùy
  ý, không thực thi code, từ chối khóa trùng lặp và cấu trúc alias bùng nổ.
- **FR-012**: Hệ thống MUST NOT thực thi, import hoặc tải động bất kỳ nội dung nào từ package.

**Validation & errors**

- **FR-013**: Mỗi lỗi MUST gồm mã lỗi ổn định (dùng được trong test và công cụ), file liên quan,
  vị trí trường dạng đường dẫn, và thông điệp dễ hiểu.
- **FR-014**: Hệ thống MUST báo tất cả lỗi phát hiện được trong cùng một lần kiểm tra, trừ khi một lỗi
  khiến việc kiểm tra tiếp không thể thực hiện (ví dụ lỗi cú pháp, lỗi bảo mật).
- **FR-015**: Danh mục mã lỗi MUST được tài liệu hóa.

**Normalization**

- **FR-016**: Hệ thống MUST chuyển package hợp lệ thành Agent Definition bằng cách inline nội dung
  file tham chiếu và điền giá trị mặc định đã tài liệu hóa.
- **FR-017**: Output normalize MUST xác định (deterministic): cùng input cho cùng output từng byte, và
  normalize một Agent Definition đã chuẩn hóa không làm thay đổi nó (idempotent).

**Schema document**

- **FR-018**: Hệ thống MUST xuất được schema document máy đọc được cho Agent Definition, có mô tả cho
  từng trường.
- **FR-019**: Schema document MUST được lưu trong repository và quy trình kiểm tra tự động MUST thất
  bại khi nó lệch với định dạng thực tế.

**Command-line interface**

- **FR-020**: Hệ thống MUST cung cấp công cụ dòng lệnh với ba thao tác: validate một package, normalize
  một package ra Agent Definition, và xuất schema document.
- **FR-021**: Công cụ MUST trả trạng thái kết thúc phân biệt được: thành công, package không hợp lệ,
  và lỗi sử dụng/hệ thống.
- **FR-022**: Công cụ MUST hỗ trợ output dạng con người đọc và dạng có cấu trúc cho máy.

**Reference example**

- **FR-023**: Repository MUST có một example package `customer-support` tối giản, hợp lệ theo
  phiên bản này, dùng làm tài liệu sống và dữ liệu test.

### Key Entities *(include if feature involves data)*

- **Agent Package**: Thư mục authoring gồm một file cấu hình chính và các file prompt được tham chiếu.
  Có thể chứa đường dẫn tương đối. Là định dạng trao đổi.
- **Agent Definition**: Dạng chuẩn hóa, tự chứa của một Agent: phiên bản schema, loại, metadata và
  spec (execution mode, model, persona, instructions, memory, runtime limits). Không chứa đường dẫn.
  Là input duy nhất của runtime và của việc lưu version sau này.
- **Validation Error**: Một vấn đề phát hiện được: mã lỗi, file, vị trí trường, thông điệp.
- **Validation Result**: Kết quả kiểm tra: hợp lệ hay không, danh sách lỗi, và (nếu hợp lệ) Agent
  Definition.
- **Schema Document**: Mô tả máy đọc được của định dạng Agent Definition, phiên bản hóa cùng
  `apiVersion`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Người soạn nhận kết quả kiểm tra cho một package trong giới hạn kích thước trong dưới 2
  giây trên máy phát triển thông thường.
- **SC-002**: 100% các trường hợp trong danh mục package lỗi (tối thiểu một trường hợp cho mỗi mã lỗi
  được tài liệu hóa) bị từ chối với đúng mã lỗi và đúng vị trí.
- **SC-003**: 0 trường hợp trong bộ kiểm thử bảo mật (path traversal, symlink, file quá lớn, loại file
  sai, cấu trúc khai thác parser) dẫn tới việc đọc nội dung ngoài package hoặc thực thi code.
- **SC-004**: Normalize cùng một package lặp lại 10 lần cho 10 output giống hệt nhau; normalize lại
  output cho kết quả không đổi.
- **SC-005**: Với một package chứa 5 lỗi độc lập, người dùng thấy cả 5 lỗi trong một lần chạy.
- **SC-006**: Một Agent mới (khác customer-support) có thể được viết và validate thành công chỉ dựa
  trên schema document và tài liệu, không cần đọc mã nguồn.
- **SC-007**: Mọi thay đổi định dạng mà không cập nhật schema document đều bị quy trình kiểm tra tự
  động phát hiện.

## Assumptions

- **Strict by default**: trường không xác định và section chưa hỗ trợ bị *từ chối* thay vì cảnh báo,
  để tránh cấu hình bị bỏ qua âm thầm. Sẽ nới lỏng nếu có nhu cầu thực tế (ví dụ cho phép extension
  fields có tiền tố riêng).
- Chỉ system instructions được phép tham chiếu file trong phiên bản này; các tham chiếu khác sẽ được
  thêm khi các section tương ứng xuất hiện.
- Giới hạn mặc định đề xuất (chốt trong plan): 1 MB mỗi file, 5 MB toàn package, tối đa 100 file;
  loại file được phép: `.yaml`, `.yml`, `.json`, `.md`, `.txt`; mã hóa UTF-8.
- Prompt templates có biến, composition và preview thuộc feature sau (Prompt Engine), không thuộc F001.
- Kiểm tra provider/model có thực sự tồn tại (registry) thuộc F002/F004; F001 chỉ kiểm tra định dạng.
- Migration giữa các phiên bản schema chưa được xây dựng (chưa có phiên bản thứ hai); chỉ cần cơ chế
  nhận diện và từ chối phiên bản không hỗ trợ.
- Không có database, API hay giao diện web trong feature này; người dùng tương tác qua dòng lệnh.
- Feature này đồng thời thiết lập nền tảng chất lượng tối thiểu cho repository (quản lý dependency,
  test tự động, lint, kiểm tra kiểu, CI) vì đây là feature code đầu tiên; chi tiết nằm trong plan.
- Người dùng chính của CLI là Developer và Designer có quen thuộc với file cấu hình.

## Out of Scope

- Agent Runtime, gọi LLM, hội thoại (F002+).
- Tools, knowledge, workflow, intents/entities/slots, guardrails, evaluation, observability,
  deployment sections.
- Lưu trữ, import vào database, export từ database, versioning/publish (F006, F008).
- Migration schema thực tế; nạp package từ archive (zip) hoặc URL.
- Giao diện web, Visual Agent Builder.
