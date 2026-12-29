# Labs

Mỗi lab thêm một phần lõi vào Clausia. Bạn viết code trong `src/clausia/`, test trong thư mục lab cho biết khi nào đúng.
Test đang đỏ vì module chưa tồn tại; đó là điểm xuất phát.

```powershell
.\.venv\Scripts\python -m pip install -e ".[api,dev,ml]"
.\.venv\Scripts\python -m pytest labs/01_metrics -q
```

| Lab | Module cần viết | Trạng thái |
| --- | --- | --- |
| [1. Metric và phân tích lỗi](01_metrics/README.md) | `clausia.evaluation.ranking` | Sẵn sàng |
| [2. Chia đoạn theo điều khoản](02_chunking/README.md) | `clausia.ingest.clauses` | Sẵn sàng |
| [3. Tìm bằng embedding](03_dense/README.md) | `clausia.retrieval.dense` | Sẵn sàng |
| [4. Hybrid và rerank](04_hybrid/README.md) | `clausia.retrieval.fusion`, `clausia.retrieval.rerank` | Sẵn sàng |
| [13. Tự train trợ lý chat](13_chat_router/README.md) | `clausia.training.chat_data` | Sẵn sàng |

Đề của lab 5–12 nằm trong [roadmap](../docs/roadmap.md).

## Cách làm một lab

1. Đọc chương GUIDE được chỉ định, tự tính lại ví dụ bằng tay.
2. Đọc test trước khi viết code. Viết đến khi test xanh.
3. Ghi dự đoán: con số nào sẽ thay đổi và vì sao.
4. Chạy thí nghiệm trên **validation**, ghi kết quả vào [docs/results.md](../docs/results.md), kể cả khi kết quả kém hơn.
5. Đọc ít nhất 10 trường hợp sai rồi viết ra nguyên nhân.
6. Trả lời thành tiếng các câu hỏi phỏng vấn ở cuối đề.

Tập test chỉ dùng một lần, sau khi đã chốt cấu hình cuối.
