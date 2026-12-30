# Chia task

Ai làm gì, theo từng mốc. Điều kiện qua mốc nằm trong [lộ trình](roadmap.md), quy trình nhánh và PR nằm trong
[CONTRIBUTING.md](../CONTRIBUTING.md). Đánh dấu `[x]` trong chính PR hoàn thành việc đó.

## Phần phụ trách

| | Trang | Nghĩa |
| --- | --- | --- |
| Vai | CV và xử lý tài liệu | NLP và LLM |
| Nhánh | `trang-cv` | `nghia-nlp` |
| Ghi chép | [trang.md](notes/trang.md) | [nghia.md](notes/nghia.md) |
| Module | `ingest`, `vision`, `storage`, `jobs` | `retrieval`, `generation`, `assistant`, `review`, `training`, `api/search.py` |
| Hệ thống | PostgreSQL, hàng đợi, Docker, giám sát | Đăng nhập, phân quyền, nhật ký, phê duyệt |
| Giao diện | `features/viewer`; kho hồ sơ, đối chiếu bản ký | `features/start`, `features/search`, `features/review`, `features/chat`; quy tắc, phê duyệt |
| Lab | 5, 6, 11, 14–16 | 1–4, 7–10, 13 |
| Điểm nhấn | OCR tiếng Việt, phát hiện bản ký bị sửa, xử lý tài liệu quy mô lớn | Chatbot tự train, RAG có dẫn nguồn, kiểm định model |

**Dùng chung:** `types.py`, `evaluation`, phần còn lại của `api`, `components`, `utils`, `types` và `styles` của giao diện, lab 12. Module
chưa có trong repo được tạo khi có code chạy được.

## M1. Đo thật

Hai người làm song song, không chờ nhau.

**Trang**

- [ ] Cài môi trường, chạy ứng dụng với hợp đồng mẫu
- [ ] [Lab 5](../labs/05_ocr/README.md): đo lỗi OCR, xử lý ảnh, ghép dòng thành trang
- [ ] Làm 50 trang scan tiếng Việt, để riêng 20 trang làm test
- [ ] Nối PaddleOCR vào API: chỉ trang không có lớp chữ mới qua OCR
- [ ] Đọc DOCX
- [ ] Khung đọc hiển thị bản scan và ghi rõ trang nào đọc bằng OCR

**Nghĩa**

- [ ] Cài Ollama theo [hướng dẫn](running-llm.md), chạy vòng so [8 model](models.md) cho chatbot
- [ ] Thử hỏi đáp với model thật trên 10 câu, ghi lại câu sai
- [x] [Lab 1](../labs/01_metrics/README.md): khoảng tin cậy và phân tích lỗi
- [x] [Lab 2](../labs/02_chunking/README.md): chia đoạn theo điều khoản
- [x] Giao diện rà soát và so sánh hai phiên bản
- [x] Giao diện chat

**Cả hai**

- [ ] Thống nhất giấy phép và quyền sở hữu
- [ ] Chọn 30 hợp đồng tiếng Việt, viết [hướng dẫn gán nhãn](data-gaps.md#kế-hoạch-gán-nhãn-tiếng-việt)

## M2. Hồ sơ

Lược đồ PostgreSQL phải xong trước phần đăng nhập và nhật ký.

**Trang**

- [ ] Lược đồ PostgreSQL có cột công ty ở mọi bảng, kèm migration
- [ ] Lưu tệp gốc và phiên bản, xóa theo yêu cầu
- [ ] [Lab 16](../labs/README.md#16-xử-lý-nền-và-đo-tải): OCR chạy nền, có tiến độ, thử lại và hủy
- [ ] Giao diện kho hồ sơ, tải nhiều tệp, gắn phụ lục với hợp đồng chính

**Nghĩa**

- [ ] Đăng nhập, vai trò và phân quyền theo công ty
- [ ] Nhật ký thao tác, không chứa nội dung hợp đồng
- [ ] [Lab 3](../labs/03_dense/README.md) và [lab 4](../labs/04_hybrid/README.md): embedding, hybrid, rerank
- [ ] Lưu vector bằng pgvector nếu lab 4 cho thấy đáng dùng

**Cả hai**

- [ ] Test hai công ty không đọc được dữ liệu của nhau, qua mọi route
- [ ] Gán nhãn chung 10 hợp đồng, đo độ đồng thuận

## M3. Rà theo quy tắc

`Block` trong `types.py` phải xong trước khi làm bảng và chữ ký.

**Trang**

- [ ] [Lab 6](../labs/README.md#6-layout-và-thứ-tự-đọc): bố cục, thứ tự đọc, `Block`
- [ ] [Lab 14](../labs/README.md#14-bảng-chữ-ký-và-con-dấu): bảng giá, chữ ký, con dấu
- [ ] Mở trích dẫn đúng vùng trên bản scan

**Nghĩa**

- [ ] [Lab 7](../labs/README.md#7-fine-tune-ner): trích các bên, mã số thuế, giá trị, thời hạn
- [ ] [Lab 8](../labs/README.md#8-phân-loại-điều-khoản-và-nli): phân loại điều khoản và suy luận
- [ ] Quy tắc công ty với ba mức: mong muốn, chấp nhận được, phải duyệt
- [ ] Giao diện soạn quy tắc và xem chỗ lệch
- [ ] Giải thích điều khoản bằng tiếng Việt dễ hiểu, đặt cạnh nguyên văn

**Cả hai**

- [ ] Gán nhãn 20 hợp đồng còn lại, khóa tập test
- [ ] Nói chuyện với ít nhất 5 công ty trước khi chốt mẫu quy tắc

## M4. Đối chiếu bản ký

Phần so nghĩa nhận các đoạn khác nhau do lab 15 tìm ra.

**Trang**

- [ ] Tạo các cặp bản duyệt và bản scan có chỗ sửa biết trước
- [ ] [Lab 15](../labs/README.md#15-đối-chiếu-bản-scan-với-bản-duyệt): tách lỗi OCR khỏi thay đổi thật
- [ ] Giao diện xem song song hai tài liệu
- [ ] Xuất DOCX có tracked changes

**Nghĩa**

- [ ] Phân loại thay đổi: đổi nghĩa, đổi con số, chỉ đổi câu chữ
- [ ] Kho câu mẫu đã duyệt và đề xuất câu thay thế

## M5. Quy trình

**Trang**

- [ ] Nhắc hạn gia hạn và hạn báo trước, xuất `.ics` sau khi người dùng xác nhận
- [ ] Bảng theo dõi hợp đồng
- [ ] Báo cáo PDF gồm mục đã xem, trích dẫn, số trang và ghi chú

**Nghĩa**

- [ ] [Lab 9](../labs/README.md#9-đánh-giá-rag): đánh giá RAG
- [ ] [Lab 13](../labs/13_chat_router/README.md): tự train chatbot
- [ ] Hỏi trên cả kho hợp đồng, theo đúng quyền của người hỏi
- [ ] Giao việc, bình luận và duyệt

**Cả hai**

- [ ] [Lab 12](../labs/README.md#12-agent-rà-soát): agent rà soát

## M6. Bán thử

**Trang**

- [ ] Docker Compose cài được trên máy sạch, không cần internet khi chạy
- [ ] Sao lưu, khôi phục và xóa theo hạn
- [ ] Giám sát và đo tải
- [ ] Web demo trên Vercel với hợp đồng mẫu đã xử lý sẵn

**Nghĩa**

- [ ] Che thông tin cá nhân trước khi gửi tới model bên ngoài
- [ ] Bộ thử prompt injection chạy trong CI
- [ ] Giới hạn lượt dùng cho API

**Cả hai**

- [ ] Hoàn tất [điều kiện để bán](product.md#điều-kiện-để-bán)

## M7. Mở rộng

**Trang**

- [ ] [Lab 11](../labs/README.md#11-vlm-đọc-thẳng-trang): VLM so với OCR và LLM

**Nghĩa**

- [ ] [Lab 10](../labs/README.md#10-qlora): QLoRA
- [ ] Đối chiếu luật Việt Nam, chỉ với nguồn còn hiệu lực và có người chuyên môn rà lại
