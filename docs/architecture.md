# Kiến trúc DocAI

Một ứng dụng React gọi FastAPI. Người dùng gửi một hợp đồng và cụm từ cần tìm. Backend đọc văn bản, xếp hạng các đoạn và trả về trích dẫn. Với PDF, trình duyệt mở chính tệp người dùng đã chọn ở trang tương ứng.

## Luồng tìm kiếm

1. `frontend/src/App.tsx` nhận PDF có lớp chữ hoặc TXT UTF-8. `POST /contracts/search` nhận multipart gồm `file`, `query` và `limit` (mặc định 5, tối đa 20).
2. `docai.documents` đọc PDF theo trang bằng pypdf và giải mã TXT. Giới hạn mỗi lần tìm là 8 MiB, 200 trang PDF và một triệu ký tự. PDF có trang trống vẫn giữ nguyên số trang. Nếu cả file không trích được chữ, API trả 422.
3. `docai.retrieval` tách đoạn theo dòng trống. Đoạn dài chia thành cửa sổ 100 từ, bước 80 từ. BM25 tính độ hiếm của từ trong các đoạn của chính hợp đồng và trả các đoạn có điểm dương. Khi bằng điểm, kết quả giữ thứ tự nguồn.
4. Kết quả giữ nguyên đoạn trích và cặp offset `[start, end)` tính theo ký tự Unicode trong văn bản đã đọc của trang. PDF dùng số trang vật lý bắt đầu từ 1. TXT dùng offset trong toàn tệp và `page_number=null`. `pages_without_text` liệt kê các trang PDF cần OCR để tìm kiếm.
5. Lệnh đánh giá gọi cùng hàm đọc và tìm kiếm. Mỗi câu hỏi cần đúng số trang và một trích đoạn tham chiếu khớp vị trí. Báo cáo tính Hit@k và MRR@k trên các câu có đáp án và đếm riêng câu vô đáp án nhưng vẫn trả kết quả.

Backend xử lý từng request, không có cơ sở dữ liệu hợp đồng. Trình đọc PDF phụ thuộc lớp văn bản và thứ tự đọc mà PDF cung cấp. Tìm từ khóa chỉ trả đoạn ứng viên, có thể bỏ sót điều khoản viết bằng từ đồng nghĩa hoặc kéo dài qua hai trang.

## Hướng mở rộng

`track_a/` chứa khung OCR/layout cho tài liệu scan. `track_b/` chứa prompt và bộ đọc JSON cho VLM. Hai route `POST /parse/classic` và `POST /parse/vlm` còn trả 501. Kết quả tìm kiếm dùng `SearchResult` riêng vì xác suất, risk và trường trích xuất của schema parse cũ có ý nghĩa khác. Chiến lược thử model và điều kiện dùng dữ liệu nằm trong [roadmap](roadmap.md).
