# Lab 1. Metric và phân tích lỗi

**GUIDE:** chương 1 (precision, recall, khoảng tin cậy) và chương 2 (metric xếp hạng).

BM25 đạt Hit@5 khoảng 0,49 trên CUAD validation. Lab này trả lời hai câu: con số đó chắc chắn đến đâu, và BM25 sai ở đâu.

## Viết `src/clausia/evaluation/ranking.py`

```python
def average_precision(relevance: list[bool], total_relevant: int) -> float: ...
def graded_ndcg(grades: list[int], all_grades: list[int], k: int) -> float: ...
def bootstrap_ci(
    groups: dict[str, list[float]], samples: int = 1000, seed: int = 0
) -> tuple[float, float, float]: ...
```

- `average_precision` chia cho **tổng số** đoạn liên quan, kể cả đoạn không được trả về.
- `graded_ndcg` dùng gain `2**grade - 1`. `grades` là điểm của các đoạn theo thứ tự trả về, `all_grades` là mọi điểm đã chấm cho truy vấn. Không có đoạn nào điểm dương thì trả 0.
- `bootstrap_ci` trả `(trung bình, cận dưới 2,5%, cận trên 97,5%)`. Lấy mẫu lại theo **hợp đồng**, vì các truy vấn trong cùng hợp đồng phụ thuộc nhau. Cùng `seed` phải cho cùng kết quả.

## Thí nghiệm

```powershell
.\.venv\Scripts\python -m clausia.evaluation.cuad --rows runs/bm25.jsonl
```

Mỗi dòng trong `runs/bm25.jsonl` là một truy vấn. Từ đó:

1. Tính khoảng tin cậy 95% cho Hit@5.
2. Lập bảng 5 loại điều khoản tốt nhất và 5 loại kém nhất, kèm số truy vấn. Loại nào có quá ít mẫu để kết luận?
3. Đọc 20 truy vấn trượt. Gắn mỗi lỗi một nhãn: khác từ, sai cách chia đoạn, truy vấn mơ hồ, nhãn đáng ngờ, lỗi khác.

## Đạt khi

- `pytest labs/01_metrics -q` xanh.
- `docs/results.md` có khoảng tin cậy và bảng nhãn lỗi. Bảng này quyết định thứ tự ưu tiên của lab 2–4.

## Câu hỏi phỏng vấn

- MRR và nDCG khác nhau thế nào? Khi nào MRR gây hiểu nhầm?
- Vì sao lấy mẫu lại theo truy vấn cho khoảng tin cậy quá hẹp ở đây?
- Hit@5 tăng từ 0,49 lên 0,51. Làm sao biết đó không phải nhiễu?
