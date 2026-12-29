# Lab 3. Tìm bằng embedding

**GUIDE:** chương 2 (embedding, contrastive learning, ANN) và chương 3 (Transformer, pooling).

BM25 chỉ khớp từ. Loại *Rofr/Rofo/Rofn* đạt Hit@5 0,05 vì hợp đồng viết "right of first refusal". Embedding đưa truy vấn và đoạn vào cùng không gian vector để so theo nghĩa.

## Viết `src/clausia/retrieval/dense.py`

```python
def mean_pool(hidden: np.ndarray, mask: np.ndarray) -> np.ndarray: ...


class DenseIndex:
    def __init__(self, passages, embed_passages, embed_query=None): ...
    def search(self, query: str, limit: int) -> list[Passage]: ...
```

- `hidden` có dạng `(batch, tokens, dim)`, `mask` có dạng `(batch, tokens)`. Token padding không được ảnh hưởng tới vector.
- `embed_passages` nhận `list[str]`, trả mảng `(n, dim)`. `embed_query` mặc định dùng chung hàm đó; một số model cần tiền tố riêng cho truy vấn.
- Xếp hạng theo cosine. Tính vector của các đoạn một lần khi tạo index. Khi bằng điểm, giữ thứ tự trong hợp đồng.
- Truy vấn không có chữ hoặc số thì ném `ValueError`, giống `BM25Index`.

Test dùng hàm embedding giả. Sau đó bạn tự viết hàm thật bằng `transformers`.

## Thí nghiệm

Bắt đầu với `BAAI/bge-small-en-v1.5` (MIT, 33 triệu tham số, tải khoảng 130 MB). Đọc model card để biết cách pooling và tiền tố truy vấn; model này không dùng mean pooling.

1. Chạy `cuad.evaluate(..., build=...)` trên 30 hợp đồng validation, dùng đúng 30 hợp đồng đó để chạy lại BM25.
2. So theo loại điều khoản. Loại nào embedding thắng, loại nào thua?
3. Chạy thêm ít nhất hai model mới trong [models.md](../../docs/models.md) trên cùng 30 hợp đồng. Mỗi model có cách pooling và tiền tố riêng.
4. Thử bản dùng sai pooling để thấy điểm giảm bao nhiêu.
5. Hỏi bằng tiếng Việt trên hợp đồng tiếng Anh. Model tiếng Anh và model đa ngữ khác nhau thế nào?

## Đạt khi

- `pytest labs/03_dense -q` xanh.
- `docs/results.md` có bảng BM25 so với dense, độ trễ lập chỉ mục và độ trễ truy vấn.

## Câu hỏi phỏng vấn

- Bi-encoder và cross-encoder khác nhau ở đâu? Vì sao không dùng cross-encoder cho mọi đoạn?
- Vì sao chuẩn hóa L2 rồi thì tích vô hướng, cosine và khoảng cách Euclid cho cùng thứ hạng?
- Với một hợp đồng 200 đoạn, có cần FAISS hay HNSW không? Khi nào thì cần?
