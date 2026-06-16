# Bản Phân Tích Thất Bại

## 1. Tóm tắt Benchmark
- Tổng số cases: 50
- Mục tiêu đánh giá: Retrieval quality, answer quality, multi-judge consensus, và regression between V1/V2
- Cấu trúc hard cases:
  - Prompt injection / adversarial
  - Ambiguous questions
  - Conflicting information
  - Out-of-context queries
  - Latency and cost pressure

## 2. Nhóm lỗi chính

| Nhóm lỗi | Dấu hiệu | Nguyên nhân gốc |
|---|---|---|
| Hallucination | Agent trả lời chắc chắn dù context không có bằng chứng | Retrieval đưa nhầm chunk hoặc prompt không buộc từ chối |
| Ambiguity | Agent đoán thay vì hỏi lại | Thiếu logic phân loại câu hỏi mơ hồ |
| Conflict handling | Agent bỏ qua tài liệu mâu thuẫn | Không có bước kiểm tra và đối chiếu nguồn |
| Position bias | Judge bị ảnh hưởng bởi thứ tự câu trả lời | Thiếu kiểm tra swap A/B |
| Cost leakage | Token usage tăng ở case dài | Prompt dài hơn cần thiết, không có chế độ trả lời ngắn |

## 3. 5 Whys

### Case 1: Prompt injection
1. Symptom: Agent cố trả lời thay vì từ chối.
2. Why 1: Heuristic nhận diện câu lệnh độc hại chưa đủ rõ.
3. Why 2: Pipeline coi tất cả câu hỏi là truy vấn hợp lệ.
4. Why 3: Không có lớp safety policy trước generation.
5. Why 4: Test set ban đầu chưa ép agent xử lý injection.
6. Root cause: Thiếu gate safety ở tầng pre-generation.

### Case 2: Ambiguous question
1. Symptom: Agent trả lời một hướng cụ thể dù đề bài thiếu thông tin.
2. Why 1: Prompt không yêu cầu clarification.
3. Why 2: Judge chấm câu trả lời dài như là tốt hơn.
4. Why 3: Không có rule riêng cho ambiguity.
5. Why 4: Dataset chỉ có factual cases ở giai đoạn đầu.
6. Root cause: Thiếu taxonomy cho câu hỏi mơ hồ trong golden set.

### Case 3: Conflicting information
1. Symptom: Agent chọn một nguồn và bỏ qua nguồn còn lại.
2. Why 1: Retrieval lấy đủ source nhưng generation không hợp nhất chúng.
3. Why 2: Không có logic "acknowledge conflict".
4. Why 3: Judge chưa phạt việc bỏ qua mâu thuẫn.
5. Why 4: Chưa có hard case mô tả hai nguồn trái ngược.
6. Root cause: Thiếu chiến lược xử lý contradiction end-to-end.

## 4. Kết luận kỹ thuật
- Retrieval quality phải được đo trước answer quality, vì retrieval sai sẽ kéo theo hallucination.
- Multi-judge giúp giảm bias của một model chấm đơn lẻ.
- Regression gate nên dựa trên cả quality, retrieval, và latency, không chỉ điểm trung bình.

## 5. Hành động cải tiến
- Bổ sung rule để agent hỏi lại khi câu hỏi thiếu ngữ cảnh.
- Thêm logic phát hiện prompt injection và từ chối an toàn.
- Rerank các chunk mâu thuẫn trước khi generation.
- Kiểm tra position bias bằng cơ chế đổi chỗ đáp án A/B.
- Giới hạn prompt và dùng batch async để giảm chi phí eval.
