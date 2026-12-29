# Lab 4. Hybrid và rerank

**GUIDE:** chương 2 (RRF, cross-encoder) và chương 7 (độ trễ).

BM25 mạnh ở từ hiếm và số điều khoản, embedding mạnh ở diễn đạt khác từ. Lab này gộp hai danh sách rồi dùng model chậm hơn để xếp lại nhóm đầu.

## Viết `src/clausia/retrieval/fusion.py`

```python
def reciprocal_rank_fusion(
    rankings: list[list[Passage]], limit: int, k: int = 60
) -> list[Passage]: ...


class HybridRetriever:
    def __init__(self, retrievers: list[Retriever], candidates: int = 50): ...
```

## Viết `src/clausia/retrieval/rerank.py`

```python
class RerankRetriever:
    def __init__(self, base: Retriever, score, candidates: int = 50): ...
```

- RRF cộng `1 / (k + hạng)`, hạng bắt đầu từ 1. Hai `Passage` là một khi trùng trang, `start` và `end`.
- `score(query, texts)` trả một điểm cho mỗi đoạn, cao hơn là liên quan hơn. Gọi một lần cho cả nhóm, không gọi khi không có ứng viên.
- Cả hai lấy `max(limit, candidates)` ứng viên từ bước trước rồi mới cắt còn `limit`.

## Thí nghiệm

1. CUAD validation: BM25, dense, hybrid, hybrid + rerank.
2. ACORD validation: `clausia.evaluation.acord.load("validation")`, đo `graded_ndcg@10` từ lab 1. Đoạn không có trong qrels là **chưa chấm**, không phải sai; báo số đoạn chưa chấm trong top 10.
3. Đo **recall của nhóm ứng viên** trước khi rerank. Đây là trần của bước rerank.
4. Vẽ nDCG theo p95 với 10, 25, 50, 100 ứng viên.

Model gợi ý: `cross-encoder/ms-marco-MiniLM-L6-v2` (23 triệu tham số, tiếng Anh) để chạy nhanh trên CPU, rồi so với `BAAI/bge-reranker-v2-m3` (568 triệu tham số, đa ngữ, tải 2,27 GB) và `hindsight-ai/hs-rerank-1` (2026, 114 triệu tham số) trên 10 hợp đồng.

ACORD validation chỉ có 6 truy vấn, nên dùng nó để kiểm tra code. Muốn chọn cấu hình, tách thêm một phần từ train.

## Đạt khi

- `pytest labs/04_hybrid -q` xanh.
- `docs/results.md` có bảng chất lượng cùng độ trễ, và quyết định cấu hình mặc định cho API.
- Nếu hybrid thắng, thay `BM25Index` trong `src/clausia/api/deps.py`. Bộ đánh giá và API phải dùng cùng một class.

## Câu hỏi phỏng vấn

- Vì sao RRF dùng thứ hạng thay vì cộng điểm BM25 với cosine?
- Rerank không cải thiện gì. Bạn kiểm tra điều gì trước tiên?
- Ngân sách 300 ms cho truy xuất thì bạn phân bổ thế nào?
