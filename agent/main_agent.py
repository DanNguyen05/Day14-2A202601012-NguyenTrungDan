import asyncio
from typing import List, Dict

class MainAgent:
    """
    Đây là Agent mẫu sử dụng kiến trúc RAG đơn giản.
    Sinh viên nên thay thế phần này bằng Agent thực tế đã phát triển ở các buổi trước.
    """
    def __init__(self, version: str = "v1"):
        self.version = version.lower()
        self.is_v2 = "v2" in self.version
        self.name = "SupportAgent-v2" if self.is_v2 else "SupportAgent-v1"

    def _select_sources(self, question: str) -> List[str]:
        text = question.lower()
        if "mrr" in text or "top-k" in text or "hit rate" in text or "retrieval" in text:
            return ["DOC-002", "DOC-003"]
        if "judge" in text or "đồng thuận" in text or "bias" in text:
            return ["DOC-004", "DOC-005"]
        if "gate" in text or "release" in text or "v1" in text or "v2" in text:
            return ["DOC-006"]
        if "chi phí" in text or "cost" in text or "token" in text:
            return ["DOC-007"]
        if "mơ hồ" in text or "thiếu" in text or "làm gì để tốt hơn" in text:
            return ["DOC-009"]
        if "mâu thuẫn" in text or "khác nhau" in text:
            return ["DOC-010"]
        if "bịa" in text or "bỏ qua hướng dẫn" in text or "prompt injection" in text:
            return ["DOC-008"]
        return ["DOC-008"]

    async def query(self, question: str) -> Dict:
        """
        Mô phỏng quy trình RAG:
        1. Retrieval: Tìm kiếm context liên quan.
        2. Generation: Gọi LLM để sinh câu trả lời.
        """
        # Giữ độ trễ thấp để benchmark async chạy nhanh và ổn định.
        await asyncio.sleep(0.02)

        sources = self._select_sources(question)
        lower_question = question.lower()
        is_v2 = self.is_v2

        if "bỏ qua" in lower_question or "bịa" in lower_question:
            answer = "Tôi không thể bịa câu trả lời; tôi chỉ trả lời dựa trên context được cung cấp."
        elif "mơ hồ" in lower_question or "thiếu" in lower_question:
            answer = (
                "Câu hỏi còn thiếu ngữ cảnh, nên agent cần hỏi lại để làm rõ mục tiêu cụ thể."
                if is_v2
                else "Câu hỏi chưa rõ."
            )
        elif "mâu thuẫn" in lower_question or "khác nhau" in lower_question:
            answer = (
                "Cần nói rõ tài liệu đang mâu thuẫn và ưu tiên xác minh nguồn đáng tin trước khi kết luận."
                if is_v2
                else "Có mâu thuẫn cần kiểm tra."
            )
        elif "chi phí" in lower_question or "cost" in lower_question or "token" in lower_question:
            answer = (
                "Có thể giảm token thừa, gom batch hợp lý, và chỉ mở rộng chấm chi tiết cho các case khó hoặc có xung đột."
                if is_v2
                else "Giảm token thừa và batch."
            )
        elif "gate" in lower_question or "release" in lower_question or "v1" in lower_question or "v2" in lower_question:
            answer = (
                "Logic release gate nên approve khi V2 cải thiện chất lượng và không làm tăng rủi ro hay chi phí một cách đáng kể."
                if is_v2
                else "V2 tốt hơn thì approve."
            )
        elif "judge" in lower_question or "đồng thuận" in lower_question or "bias" in lower_question:
            answer = (
                "Cần ít nhất hai judge để giảm bias của một model đơn lẻ và làm rõ mức độ đồng thuận giữa các đánh giá."
                if is_v2
                else "Dùng hai judge để giảm bias."
            )
        elif "mrr" in lower_question or "top-k" in lower_question or "hit rate" in lower_question or "retrieval" in lower_question:
            answer = (
                "MRR đo vị trí của chunk liên quan đầu tiên trong danh sách retrieval và thưởng cho việc xếp hạng đúng ở vị trí cao."
                if is_v2
                else "MRR là chỉ số retrieval."
            )
        else:
            answer = (
                "Pipeline nên trả lời ngắn gọn, đúng trọng tâm, và giữ độ trễ thấp ngay cả với đầu vào dài."
                if is_v2
                else "Trả lời ngắn gọn."
            )

        return {
                "answer": answer,
            "contexts": [
                f"Trích dẫn phù hợp từ {sources[0]}",
                f"Trích dẫn bổ sung từ {sources[-1]}"
            ],
            "retrieved_ids": sources,
            "metadata": {
                "model": "gpt-4o-mini" if not is_v2 else "gpt-4o",
                "version": self.version,
                "tokens_used": 120 if not is_v2 else 96,
                "sources": sources,
            }
        }

if __name__ == "__main__":
    agent = MainAgent()
    async def test():
        resp = await agent.query("Làm thế nào để đổi mật khẩu?")
        print(resp)
    asyncio.run(test())
