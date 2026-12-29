# Lab 2. Chia đoạn theo điều khoản

**GUIDE:** chương 6, phần chunking.

Bộ chia hiện tại cắt theo dòng trống, rồi dùng cửa sổ 100 từ. Nó không biết hợp đồng có số điều khoản, nên một đoạn có thể chứa cuối điều 7 và đầu điều 8.

## Viết `src/clausia/ingest/clauses.py`

```python
def split_clauses(pages: list[SourcePage], max_words: int = 150) -> list[Passage]: ...
```

- Bắt đầu đoạn mới tại dòng tiêu đề: `12. Termination`, `3.2 Notice`, `Section 4 ...`, `ARTICLE IV ...`.
- Dòng bị ngắt giữa câu như `30 days after receipt` không phải tiêu đề.
- Điều khoản dài hơn `max_words` từ phải được chia tiếp. Đếm từ bằng `WORD` trong `clausia.ingest.chunking`.
- `page.text[p.start:p.end] == p.text`, không làm mất từ nào, và mỗi đoạn nằm trong một trang.

## Thí nghiệm

`clausia.evaluation.cuad.evaluate` nhận tham số `chunker`:

```python
from clausia.evaluation import cuad
from clausia.ingest.clauses import split_clauses

contracts = cuad.load()
splits = cuad.assign_splits(contracts)
validation = [c for c in contracts if splits[c.title] == "validation"]
print(cuad.evaluate(validation, chunker=split_clauses)["overall"])
```

1. Với `split_passages`, thử cửa sổ 50, 100, 200, 400 từ và overlap 0%, 20%, 50%.
2. So với `split_clauses` ở vài giá trị `max_words`.
3. Đoạn dài hơn chứa nhiều đáp án hơn nhưng tốn token hơn. So thêm ở **cùng ngân sách**: tổng số từ trong top-k xấp xỉ nhau.

## Đạt khi

- `pytest labs/02_chunking -q` xanh.
- `docs/results.md` có bảng theo cấu hình, gồm span recall, MRR và số từ trung bình gửi cho LLM.
- Chọn một cấu hình và nêu lý do. Nếu cách mới không tốt hơn, giữ cách cũ.

## Câu hỏi phỏng vấn

- Overlap giải quyết vấn đề gì và gây ra chi phí gì?
- Vì sao so hai kích thước đoạn ở cùng k là không công bằng?
- Điều khoản vắt qua hai trang thì xử lý thế nào mà vẫn dẫn đúng trang?
