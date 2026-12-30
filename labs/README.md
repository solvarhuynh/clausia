# Labs

Mỗi lab thêm một phần lõi vào Clausia. Người phụ trách tự viết code trong `src/clausia/`; test trong thư mục lab cho biết khi nào đúng.
Test của lab chưa làm đang đỏ vì module chưa tồn tại; đó là điểm xuất phát. Lab làm xong thì thêm vào `testpaths` trong
`pyproject.toml` để CI chạy.

```powershell
.\.venv\Scripts\python -m pip install -e ".[api,dev,ml]"
.\.venv\Scripts\python -m pytest labs/01_metrics -q
```

Lab về ảnh dùng `cv` thay cho `ml`.

| Lab | Cần trước | Chạy ở | Trạng thái |
| --- | --- | --- | --- |
| [1. Metric và phân tích lỗi](01_metrics/README.md) | — | CPU | [Đã làm](../docs/results.md#bm25-trượt-vì-sao-30122026) |
| [2. Chia đoạn theo điều khoản](02_chunking/README.md) | 1 | CPU | [Đã làm](../docs/results.md#cách-chia-đoạn-trên-cuad-validation-30122026) |
| [3. Tìm bằng embedding](03_dense/README.md) | 1 | CPU | Sẵn sàng |
| [4. Hybrid và rerank](04_hybrid/README.md) | 1, 3 | CPU | Sẵn sàng |
| [5. Xử lý ảnh và OCR](05_ocr/README.md) | — | CPU | Sẵn sàng |
| [6. Layout và thứ tự đọc](#6-layout-và-thứ-tự-đọc) | 5 | CPU | Mới có đề |
| [7. Fine-tune NER](#7-fine-tune-ner) | — | Train trên Modal | Mới có đề |
| [8. Phân loại điều khoản và NLI](#8-phân-loại-điều-khoản-và-nli) | 1 | Train trên Modal | Mới có đề |
| [9. Đánh giá RAG](#9-đánh-giá-rag) | 1, Ollama | CPU | Mới có đề |
| [10. QLoRA](#10-qlora) | 8, 9 | Train trên Modal | Mới có đề |
| [11. VLM đọc thẳng trang](#11-vlm-đọc-thẳng-trang) | 5, 9 | CPU với model nhỏ | Mới có đề |
| [12. Agent rà soát](#12-agent-rà-soát) | 4, 9 | CPU | Mới có đề |
| [13. Tự train trợ lý chat](13_chat_router/README.md) | Ollama | Train trên Modal | Sẵn sàng |
| [14. Bảng, chữ ký và con dấu](#14-bảng-chữ-ký-và-con-dấu) | 6 | Train trên Modal nếu cần | Mới có đề |
| [15. Đối chiếu bản scan với bản duyệt](#15-đối-chiếu-bản-scan-với-bản-duyệt) | 5 | CPU | Mới có đề |
| [16. Xử lý nền và đo tải](#16-xử-lý-nền-và-đo-tải) | 5 | CPU, PostgreSQL | Mới có đề |

Số lab không phải thứ tự làm. Người phụ trách và thứ tự nằm trong [chia task](../docs/tasks.md).

## Cách làm một lab

1. Đọc chương GUIDE được chỉ định, tự tính lại ví dụ bằng tay.
2. Đọc test trước khi viết code. Viết đến khi test xanh.
3. Ghi dự đoán: con số nào sẽ thay đổi và vì sao.
4. Chạy thí nghiệm trên **validation**, ghi kết quả vào [docs/results.md](../docs/results.md), kể cả khi kết quả kém hơn.
5. Đọc ít nhất 10 trường hợp sai rồi viết ra nguyên nhân.
6. Trả lời thành tiếng các câu hỏi phỏng vấn ở cuối đề. Người kia hỏi thêm khi review PR.

Tập test chỉ dùng một lần, sau khi đã chốt cấu hình cuối.

## Paper nên đọc

| Lab | Paper |
| --- | --- |
| Trước lab 1 | [LegalBench-RAG](https://arxiv.org/abs/2408.10343): cùng bài toán với Clausia |
| 1 | [BM25 and Beyond](https://doi.org/10.1561/1500000019), [CUAD](https://arxiv.org/abs/2103.06268), [BEIR](https://arxiv.org/abs/2104.08663): đánh giá truy xuất trên nhiều miền |
| 3 | [Sentence-BERT](https://arxiv.org/abs/1908.10084), [DPR](https://arxiv.org/abs/2004.04906), [BGE-M3](https://arxiv.org/abs/2402.03216) |
| 4 | [Passage Re-ranking with BERT](https://arxiv.org/abs/1901.04085), [ColBERT](https://arxiv.org/abs/2004.12832) |
| 5 | [CRNN](https://arxiv.org/abs/1507.05717), [DBNet](https://arxiv.org/abs/1911.08947) |
| 6 | [LayoutLMv3](https://arxiv.org/abs/2204.08387), [DocLayNet](https://arxiv.org/abs/2206.01062) |
| 7 | [BERT](https://arxiv.org/abs/1810.04805), [ModernBERT](https://arxiv.org/abs/2412.13663), [Longformer](https://arxiv.org/abs/2004.05150) |
| 8 | [ContractNLI](https://arxiv.org/abs/2110.01799), [On Calibration of Modern Neural Networks](https://arxiv.org/abs/1706.04599) |
| 9 | [RAG](https://arxiv.org/abs/2005.11401), [RAGAS](https://arxiv.org/abs/2309.15217), [Lost in the Middle](https://arxiv.org/abs/2307.03172), [LLM làm giám khảo](https://arxiv.org/abs/2306.05685) |
| 10 | [LoRA](https://arxiv.org/abs/2106.09685), [QLoRA](https://arxiv.org/abs/2305.14314) |
| 11 | [Donut](https://arxiv.org/abs/2111.15664), [ColPali](https://arxiv.org/abs/2407.01449) |
| 12 | [ReAct](https://arxiv.org/abs/2210.03629), [vLLM/PagedAttention](https://arxiv.org/abs/2309.06180), [Indirect Prompt Injection](https://arxiv.org/abs/2302.12173) |
| 13 | [LoRA](https://arxiv.org/abs/2106.09685), [QLoRA](https://arxiv.org/abs/2305.14314) |
| 14 | [PubTables-1M](https://arxiv.org/abs/2110.00061), [Image-based table recognition](https://arxiv.org/abs/1911.10683): cách chấm bảng TEDS |

## Đề các lab chưa có test

Test được viết khi lab sắp bắt đầu, vì chữ ký hàm phụ thuộc kết quả của lab trước.

### 6. Layout và thứ tự đọc

Phát hiện tiêu đề, đoạn, bảng, chữ ký; sắp thứ tự đọc cho trang nhiều cột; giữ vị trí của từng khối trong `Block`
([kiến trúc](../docs/architecture.md#khối-trên-trang)). **Đạt khi** trích dẫn trên bản scan mở được đúng vùng trên trang, và có mAP hoặc
tỷ lệ sai thứ tự trên tập trang tự gán nhãn nhỏ.

### 7. Fine-tune NER

ContractNER, 18 loại thực thể. Căn nhãn token với subword, fine-tune một encoder, so với luật regex và LLM zero-shot. **Đạt khi** có
entity-level F1 theo từng loại và phân tích lỗi biên. Dữ liệu không có ID hợp đồng gốc, nên không khẳng định được khả năng tổng quát sang
hợp đồng mới.

### 8. Phân loại điều khoản và NLI

Phân loại 41 loại điều khoản CUAD với dữ liệu lệch lớp; suy luận ba nhãn trên ContractNLI. Loại cặp trùng train/test đã ghi trong
[kiểm kê](../data/raw/DATA_INVENTORY.md). **Đạt khi** có macro-F1, biểu đồ hiệu chuẩn, và so với baseline TF-IDF + logistic regression.

### 9. Đánh giá RAG

Tập khoảng 100 câu hỏi tự viết trên validation, một phần ba không có đáp án. Đo riêng truy xuất, độ đúng, faithfulness và tỷ lệ từ chối
đúng. Nếu dùng LLM chấm điểm, kiểm tra độ đồng thuận với người trên ít nhất 50 câu. Thêm trường hợp prompt injection. **Đạt khi** đổi
prompt thì biết được tốt lên hay tệ đi, kèm khoảng tin cậy.

### 10. QLoRA

Fine-tune LLM trên ContractNLI, so với prompt thuần, few-shot và encoder của lab 8. **Đạt khi** có bảng chất lượng, chi phí, độ trễ, và
quyết định có đáng fine-tune hay không. Model sau khi gộp và nén 4-bit phải chạy được bằng Ollama; đo lại điểm sau khi nén.

### 11. VLM đọc thẳng trang

Cùng tập trang và câu hỏi: OCR + LLM so với VLM nhận ảnh. **Đạt khi** biết loại trang nào VLM thắng, tỷ lệ trích dẫn bịa, và chi phí mỗi
trang.

### 12. Agent rà soát

Agent chạy bộ quy tắc của công ty, dùng công cụ tìm kiếm và hỏi đáp, có giới hạn số bước và ngân sách. Thêm tracing không ghi nội dung hợp
đồng, đo p50/p95 và chi phí mỗi hợp đồng. **Đạt khi** so được agent với việc chạy bộ quy tắc cố định, trên cùng hợp đồng.

### 14. Bảng, chữ ký và con dấu

Đọc bảng giá thành hàng và cột, tìm vùng chữ ký và con dấu, kể cả khi dấu đè lên chữ. Kết quả chỉ nói **có hay không và ở đâu**, không kết
luận chữ ký là thật. Tập đo gồm ít nhất 30 bảng và 50 vùng ký tự gán nhãn, chia theo hợp đồng. **Đạt khi** có F1 theo ô bảng, precision
và recall cho chữ ký và con dấu, kèm các trang đọc sai.

### 15. Đối chiếu bản scan với bản duyệt

So bản scan đã ký với bản đã duyệt, rồi tách **lỗi OCR** khỏi **thay đổi thật**. Tạo dữ liệu bằng cách sửa có chủ đích bản duyệt trước khi
in và scan: đổi số tiền, số ngày, tên bên, thêm hoặc bỏ chữ "không", chèn một câu. Giữ lại các cặp không sửa gì để đo báo nhầm.

So với hai cách đơn giản: so thẳng text OCR, và chỉ báo khi `confidence` cao. **Đạt khi** có recall theo từng loại sửa, riêng cho con số, và
số lần báo nhầm mỗi trang theo chất lượng scan. Mỗi điểm khác mở được cùng lúc trên hai tài liệu.

### 16. Xử lý nền và đo tải

OCR chạy lâu nên phải tách khỏi request. Lưu job trong PostgreSQL, worker nhận job bằng `FOR UPDATE SKIP LOCKED`, có tiến độ, thử lại, hủy
và giới hạn thời gian. Log không chứa nội dung hợp đồng. **Đạt khi** tắt worker giữa chừng mà không mất hay làm trùng job, và có bảng
p50/p95, số trang mỗi phút theo số worker và số người dùng cùng lúc.
