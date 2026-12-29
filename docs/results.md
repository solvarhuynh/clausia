# Kết quả đo

Mỗi bảng ghi đủ lệnh để chạy lại. Chỉ ghi số đã đo; thí nghiệm cho kết quả kém cũng được giữ.

## BM25 trên CUAD validation (29/12/2026)

```powershell
.\.venv\Scripts\python -m clausia.evaluation.cuad --split validation --k 5 --query-style category
```

116 hợp đồng, 21.357 đoạn, 1.556 cặp (hợp đồng, loại điều khoản) có đáp án.

| Truy vấn | Hit@5 | MRR@5 | nDCG@5 | Span recall@5 | p95 tìm kiếm |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tên điều khoản | 0,490 | 0,340 | 0,321 | 0,404 | 1,3 ms |
| Câu mô tả của CUAD | 0,461 | 0,323 | 0,307 | 0,388 | 7,1 ms |

Khoảng tin cậy bootstrap 95% của Hit@5 với tên điều khoản, lấy mẫu lại theo hợp đồng: 0,461–0,519.

**Điều khoản khó nhất với tên điều khoản:** Document Name 0,01; Volume Restriction 0,04; Rofr/Rofo/Rofn 0,05;
Parties 0,12; Exclusivity 0,17. **Dễ nhất trong các loại có ít nhất 40 mẫu:** Insurance 0,98; Renewal Term 0,90.

**Câu không có đáp án:** trong 3.200 truy vấn, BM25 vẫn trả đoạn ở 2.214 truy vấn (69%) với tên điều khoản
và cả 3.200 (100%) với câu mô tả. Từ chối trả lời phải do bước sau đảm nhiệm.

## Danh sách rà soát trên CUAD validation (29/12/2026)

```powershell
.\.venv\Scripts\python -m clausia.evaluation.checklist --split validation
```

116 hợp đồng. Mẫu câu chữ được chỉnh trên train; validation đo một lần.

| Mục | Hợp đồng có nhãn | Precision | Recall | Đúng chỗ |
| --- | ---: | ---: | ---: | ---: |
| Đơn phương chấm dứt | 49 | 0,53 | 0,90 | 0,71 |
| Tự động gia hạn | 42 | 0,87 | 0,79 | 0,71 |
| Giới hạn trách nhiệm | 63 | 0,93 | 0,87 | 0,75 |
| Phạt và bồi thường định trước | 10 | 0,70 | 0,70 | 0,70 |
| Độc quyền | 41 | 0,47 | 1,00 | 0,63 |
| Không cạnh tranh | 30 | 0,63 | 0,80 | 0,53 |
| Chuyển nhượng | 82 | 0,93 | 0,92 | 0,87 |
| Sở hữu trí tuệ | 25 | 0,58 | 0,76 | 0,52 |
| Kiểm tra sổ sách | 50 | 0,74 | 0,82 | 0,62 |
| Bảo hiểm | 40 | 0,69 | 1,00 | 0,75 |
| Luật áp dụng | 99 | 0,99 | 0,94 | 0,85 |

"Đúng chỗ" là tỷ lệ hợp đồng có nhãn mà ít nhất một trong 3 đoạn hiển thị chạm vào điều khoản chuyên gia đã đánh dấu. Precision
thấp ở "Độc quyền" và "Đơn phương chấm dứt" nghĩa là mục được báo thấy nhiều hơn nhãn. Ba mục tranh chấp, bảo mật và chậm thanh toán
không có nhãn trong CUAD nên chưa đo. Mẫu tiếng Việt chưa đo.

## Chọn chức năng cho trợ lý chat (29/12/2026)

```powershell
.\.venv\Scripts\python -m clausia.evaluation.routing
```

| Bộ chọn | Accuracy | Macro-F1 | Từ khóa đúng |
| --- | ---: | ---: | ---: |
| Luật | 0,608 | 0,606 | 0,564 |
| 8 model ứng viên ở [vòng 1](models.md) | NOT RUN | NOT RUN | NOT RUN |
| Model tự train | NOT RUN | NOT RUN | NOT RUN |

Tập có 79 tin nhắn do AI viết, dùng để chọn model, chưa có người dùng thật. Luật viết trước và không chỉnh theo tập này. Lỗi chính là đẩy nhầm về `ask`.

## Cách đọc số liệu

- Một đoạn được tính là đúng khi phần giao với đáp án chiếm ít nhất nửa bên ngắn hơn. Span recall là tỷ lệ ký tự
  đáp án nằm trong top 5.
- Số đo dựa trên text trong JSON của CUAD, chưa kiểm tra số trang PDF.
- Tên điều khoản không phải câu hỏi thật của người dùng. Con số này dùng để so các phương pháp với nhau.
- Hợp đồng chia theo tỷ lệ mục tiêu 60/20/20, thực tế 302/116/92 vì các hợp đồng gần trùng luôn đi cùng nhau. Tập test chưa được
  dùng.
- Độ trễ đo trên Ryzen 7 7840HS trong lúc có tiến trình khác chạy, chỉ nên đọc theo bậc độ lớn.

## Đo trên hợp đồng của bạn

```powershell
.\.venv\Scripts\python -m clausia.evaluation.run examples/retrieval.jsonl --k 5
```

Mỗi dòng JSON gồm `case_id`, `document`, `query` và `evidence`. Mỗi evidence có `page_number` (PDF từ 1, TXT dùng `null`), `start`
tính từ 0 và `text` nguyên văn. Mảng rỗng nghĩa là câu hỏi không có đáp án.

## Chưa đo

OCR, embedding, rerank, chất lượng câu trả lời của LLM, độ trễ của LLM trên máy: **NOT RUN**.
