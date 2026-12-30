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

Khoảng tin cậy bootstrap 95% của Hit@5 với tên điều khoản, lấy mẫu lại theo hợp đồng: 0,461–0,518. Bỏ hai loại không phải điều khoản
(*Parties* và *Document Name*) thì còn 1.324 truy vấn, Hit@5 0,565 (0,531–0,597).

**Điều khoản khó nhất với tên điều khoản:** Document Name 0,01; Volume Restriction 0,04; Rofr/Rofo/Rofn 0,05;
Parties 0,12; Exclusivity 0,17. **Dễ nhất trong các loại có ít nhất 40 mẫu:** Insurance 0,98; Renewal Term 0,90.

**Câu không có đáp án:** trong 3.200 truy vấn, BM25 vẫn trả đoạn ở 2.214 truy vấn (69%) với tên điều khoản
và cả 3.200 (100%) với câu mô tả. Từ chối trả lời phải do bước sau đảm nhiệm.

### BM25 trượt vì sao (30/12/2026)

```powershell
.\.venv\Scripts\python -m clausia.evaluation.cuad --rows runs/bm25.jsonl
.\.venv\Scripts\python -m clausia.evaluation.ranking runs/bm25.jsonl
.\.venv\Scripts\python -m clausia.evaluation.misses --count 20 --seed 0
```

| Loại, ít nhất 20 truy vấn | Truy vấn | Hit@5 | | Loại, ít nhất 20 truy vấn | Truy vấn | Hit@5 |
| --- | ---: | ---: | --- | --- | ---: | ---: |
| Insurance | 40 | 0,97 | | Document Name | 116 | 0,01 |
| Renewal Term | 42 | 0,90 | | Volume Restriction | 23 | 0,04 |
| License Grant | 60 | 0,82 | | Rofr/Rofo/Rofn | 21 | 0,05 |
| Non-Transferable License | 35 | 0,80 | | Parties | 116 | 0,12 |
| Minimum Commitment | 36 | 0,78 | | Exclusivity | 41 | 0,17 |

14 loại khác có dưới 20 truy vấn nên chưa kết luận được, ví dụ Price Restrictions chỉ có 4.

Trong 793 truy vấn trượt, **495 (62%) không có đoạn đúng nào chứa một từ nào của truy vấn**. BM25 không thể tìm ra các đoạn này, dù chia đoạn
kiểu gì. Nhãn của 20 truy vấn trượt lấy ngẫu nhiên, do AI đọc và gắn, chưa có người kiểm lại:

| Nguyên nhân | Số | Ví dụ |
| --- | ---: | --- |
| Khác từ, nghĩa gần | 7 | *Minimum Commitment* và "sells less than 50% of any year's Annual Milestone" |
| Khác từ, cùng gốc | 4 | *License Grant* và "hereby grants"; *Expiration* và "shall expire" |
| Truy vấn mơ hồ | 8 | *Parties*, *Document Name*: đáp án là tên công ty hoặc tiêu đề |
| Có từ nhưng xếp thấp | 1 | *Post-Termination Services*, đoạn đúng ở hạng 8 |
| Sai cách chia đoạn, nhãn đáng ngờ | 0 | |

**Ưu tiên rút ra:** embedding (lab 3) nhắm vào nhóm lớn nhất sửa được. Đưa từ về dạng gốc là cách rẻ cho 4/20 câu, nên thử làm mốc trước
embedding. Chia đoạn khó giúp nhiều.

## Cách chia đoạn trên CUAD validation (30/12/2026)

```powershell
.\.venv\Scripts\python -m clausia.evaluation.chunking
```

BM25, tên điều khoản, 116 hợp đồng. Cột cuối cho mọi cấu hình cùng 500 từ, rồi lấy hiệu so với mốc trên từng truy vấn.

| Cấu hình | Đoạn | Từ ở top 5 | Hit@5 | MRR@5 | Span recall@5 | Span recall, 500 từ | Hiệu, 500 từ (95%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Cửa sổ 50, chồng 0% | 28.209 | 123 | 0,454 | 0,309 | 0,327 | 0,434 | −0,031 (−0,044; −0,018) |
| Cửa sổ 50, chồng 20% | 30.617 | 128 | 0,461 | 0,315 | 0,331 | 0,435 | −0,030 (−0,041; −0,018) |
| Cửa sổ 50, chồng 50% | 37.849 | 142 | 0,447 | 0,310 | 0,325 | 0,434 | −0,031 (−0,042; −0,020) |
| Cửa sổ 100, chồng 0% | 20.577 | 205 | 0,490 | 0,339 | 0,399 | 0,463 | −0,001 (−0,008; +0,005) |
| **Cửa sổ 100, chồng 20% (đang dùng)** | 21.357 | 215 | 0,490 | 0,340 | 0,404 | 0,465 | mốc |
| Cửa sổ 100, chồng 50% | 23.797 | 236 | 0,477 | 0,338 | 0,393 | 0,448 | −0,017 (−0,024; −0,009) |
| Cửa sổ 200, chồng 0% | 17.474 | 315 | 0,522 | 0,370 | 0,449 | 0,474 | +0,009 (−0,001; +0,020) |
| Cửa sổ 200, chồng 20% | 17.673 | 328 | 0,524 | 0,369 | 0,455 | 0,468 | +0,003 (−0,009; +0,013) |
| Cửa sổ 200, chồng 50% | 18.362 | 358 | 0,521 | 0,371 | 0,450 | 0,458 | −0,007 (−0,020; +0,006) |
| Cửa sổ 400, chồng 0% | 16.386 | 451 | 0,545 | 0,388 | 0,479 | 0,464 | −0,001 (−0,013; +0,011) |
| Cửa sổ 400, chồng 20% | 16.401 | 465 | 0,544 | 0,390 | 0,479 | 0,459 | −0,005 (−0,019; +0,008) |
| Cửa sổ 400, chồng 50% | 16.492 | 502 | 0,546 | 0,392 | 0,479 | 0,461 | −0,004 (−0,017; +0,008) |
| Điều khoản, tối đa 75 | 14.414 | 205 | 0,512 | 0,361 | 0,410 | 0,467 | +0,002 (−0,012; +0,016) |
| Điều khoản, tối đa 150 | 8.795 | 363 | 0,564 | 0,408 | 0,491 | 0,478 | +0,013 (−0,002; +0,029) |
| Điều khoản, tối đa 300 | 6.281 | 603 | 0,609 | 0,444 | 0,557 | 0,464 | −0,000 (−0,018; +0,019) |
| Điều khoản, tối đa 600 | 5.225 | 942 | 0,647 | 0,474 | 0,604 | 0,439 | −0,026 (−0,048; −0,004) |

**Quyết định: giữ cửa sổ 100 từ, chồng 20%.** Ở cùng k, đoạn càng dài càng có vẻ tốt, vì năm đoạn dài chứa nhiều chữ hơn. Khi mọi cấu hình có
cùng 500 từ thì không cấu hình nào hơn mốc một cách chắc chắn. "Điều khoản, tối đa 150" đứng đầu, nhưng khoảng tin cậy chứa 0 và nó là cái cao
nhất trong 15 lần thử, nên phần hơn có thể do may. Đo lại cấu hình này cùng embedding ở lab 3.

**Phát hiện kèm theo:** top 5 hiện chỉ gửi trung bình 215 từ. Gửi tới 500 từ thì span recall tăng từ 0,404 lên 0,465 mà không đổi cách chia. Đáng
thử khi đã đo được tốc độ của LLM.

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
