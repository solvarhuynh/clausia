# Lộ trình

Clausia vừa là sản phẩm rà soát hợp đồng, vừa là nơi học CV, NLP, LLM và RAG qua việc thật. Mỗi lab thêm một phần có
thể đo được. [Vị trí ứng tuyển mục tiêu](job-fit.md) · [Kết quả đã đo](results.md) ·
[Model nên dùng](models.md) · [Dữ liệu còn thiếu](data-gaps.md)

## Hiện trạng

| Phần | Trạng thái |
| --- | --- |
| Tìm kiếm BM25 có dẫn nguồn, giao diện, API | BASELINE, đã đo trên CUAD validation |
| Hỏi đáp có kiểm tra trích dẫn | Code và test bằng LLM giả; LLM thật **NOT RUN** |
| Rà soát theo danh sách, gom ngày và số tiền, so hai phiên bản | API chạy được, không cần LLM; danh sách đã đo trên CUAD |
| Trợ lý chat | API chạy được bằng luật; chọn bằng model **NOT RUN** |
| Giao diện cho rà soát, so sánh, chat | PLANNED |
| Demo trên Vercel, fine-tune trên Modal | PLANNED |
| Lab 1–4 và 13 | Có đề và test, chờ làm |
| Lab 5–12 | PLANNED |

## Việc làm trước

1. Cài Ollama theo [hướng dẫn](running-llm.md), hỏi thử 10 câu trên hợp đồng minh họa.
2. Làm lab 1. Bảng lỗi của nó quyết định nên đầu tư vào chia đoạn, embedding hay OCR.

## Các lab

Thứ tự có thể đổi sau lab 1, nhưng cột "Cần trước" thì không.

| # | Lab | Mảng | Cần trước | Chạy ở |
| --- | --- | --- | --- | --- |
| 1 | [Metric và phân tích lỗi](../labs/01_metrics/README.md) | IR, thống kê | — | CPU |
| 2 | [Chia đoạn theo điều khoản](../labs/02_chunking/README.md) | NLP | 1 | CPU |
| 3 | [Tìm bằng embedding](../labs/03_dense/README.md) | NLP | 1 | CPU |
| 4 | [Hybrid và rerank](../labs/04_hybrid/README.md) | RAG | 1, 3 | CPU |
| 5 | Xử lý ảnh và OCR | CV | — | CPU |
| 6 | Layout và thứ tự đọc | CV | 5 | CPU |
| 7 | Fine-tune NER | NLP, DL | — | Train trên Modal |
| 8 | Phân loại điều khoản và NLI | NLP, DL | 1 | Train trên Modal |
| 9 | Đánh giá RAG | LLM | 1, Ollama | CPU |
| 10 | QLoRA | LLM, DL | 8, 9 | Train trên Modal |
| 11 | VLM đọc thẳng trang | CV, LLM | 5, 9 | CPU với model nhỏ, hoặc AI Gateway |
| 12 | Agent rà soát và vận hành | Hệ thống | 4, 9 | CPU, demo trên Vercel |
| 13 | [Tự train trợ lý chat](../labs/13_chat_router/README.md) | LLM, DL | Ollama | Train trên Modal |

### 5. Xử lý ảnh và OCR

Render trang PDF CUAD thành ảnh 150 và 300 DPI, thêm nghiêng, mờ, nhiễu, tương phản thấp. Viết `ingest/ocr.py` gồm
deskew, khử nhiễu, nhị phân hóa rồi PaddleOCR, trả về `SourcePage`. Lớp chữ của PDF làm nhãn tham chiếu sau khi rà tay
ít nhất 20 trang. **Đạt khi** có bảng CER/WER cho từng bước tiền xử lý bật/tắt, và biết Hit@5 giảm bao nhiêu khi tìm
trên text OCR.

### 6. Layout và thứ tự đọc

Phát hiện tiêu đề, đoạn, bảng, chữ ký; sắp thứ tự đọc cho trang nhiều cột; giữ bounding box cho từng đoạn. **Đạt khi**
trích dẫn mở được đúng vùng trên trang, và có mAP hoặc tỷ lệ sai thứ tự trên tập trang tự gán nhãn nhỏ.

### 7. Fine-tune NER

ContractNER, 18 loại thực thể. Căn nhãn token với subword, fine-tune một encoder, so với luật regex và LLM zero-shot.
**Đạt khi** có entity-level F1 theo từng loại và phân tích lỗi biên. Dữ liệu không có ID hợp đồng gốc, nên không khẳng
định được khả năng tổng quát sang hợp đồng mới.

### 8. Phân loại điều khoản và NLI

Phân loại 41 loại điều khoản CUAD với dữ liệu lệch lớp; suy luận ba nhãn trên ContractNLI. Loại cặp trùng train/test đã
ghi trong [kiểm kê](../data/raw/DATA_INVENTORY.md). **Đạt khi** có macro-F1, biểu đồ hiệu chuẩn, và so với baseline
TF-IDF + logistic regression.

### 9. Đánh giá RAG

Tập khoảng 100 câu hỏi tự viết trên validation, một phần ba không có đáp án. Đo riêng truy xuất, độ đúng, faithfulness
và tỷ lệ từ chối đúng. Nếu dùng LLM chấm điểm, kiểm tra độ đồng thuận với người trên ít nhất 50 câu. Thêm trường hợp
prompt injection. **Đạt khi** đổi prompt thì biết được tốt lên hay tệ đi, kèm khoảng tin cậy.

### 10. QLoRA

Fine-tune LLM trên ContractNLI, so với prompt thuần, few-shot và encoder của lab 8. **Đạt khi** có bảng chất lượng, chi
phí, độ trễ, và quyết định có đáng fine-tune hay không. Model sau khi gộp và nén 4-bit phải chạy được bằng Ollama; đo lại
điểm sau khi nén.

### 11. VLM đọc thẳng trang

Cùng tập trang và câu hỏi: OCR + LLM so với VLM nhận ảnh. **Đạt khi** biết loại trang nào VLM thắng, tỷ lệ trích dẫn
bịa, và chi phí mỗi trang.

### 12. Agent rà soát và vận hành

Agent chạy checklist, dùng công cụ tìm kiếm và hỏi đáp, có giới hạn số bước và ngân sách. Thêm tracing không ghi nội
dung hợp đồng, đo p50/p95 và chi phí mỗi hợp đồng. Đưa bản demo lên Vercel sau khi có giới hạn lượt dùng. **Đạt khi** có demo trên hợp đồng được phép công khai, và so được
agent với việc chạy checklist cố định.

## Chức năng sản phẩm nên làm tiếp

Xếp theo giá trị cho người sắp ký hợp đồng.

1. **Giao diện chat và rà soát.** API đã có; người dùng chưa bấm được.
2. **Đọc DOCX.** Bản nháp hợp đồng thường là Word.
3. **Nhắc hạn.** Đổi ngày hết hạn và thời gian báo trước thành file lịch `.ics`, sau khi người dùng xác nhận.
4. **Xuất báo cáo** gồm mục đã xem, trích dẫn, số trang và ghi chú để gửi cho luật sư.
5. **Giải thích điều khoản bằng tiếng Việt dễ hiểu**, luôn đặt cạnh nguyên văn.
6. **Che thông tin cá nhân** trước khi gửi đoạn trích tới API bên ngoài.
7. **Đối chiếu luật Việt Nam**, ví dụ mức phạt hoặc thời gian thử việc. Cần nguồn luật còn hiệu lực và người có chuyên môn rà lại.

## Quy tắc

- Dùng validation để chọn. Mở test một lần, sau khi chốt cấu hình.
- Đổi một thứ mỗi lần, so trên cùng hợp đồng và cùng k.
- Hỏi trước khi chạy GPU: ghi loại GPU, thời gian ước tính và giới hạn chi phí.
