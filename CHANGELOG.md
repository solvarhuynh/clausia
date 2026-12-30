# Changelog

Ghi thay đổi đã thực hiện. Kết quả đo nằm trong [docs/results.md](docs/results.md), việc tiếp theo trong
[docs/roadmap.md](docs/roadmap.md). Nhật ký chi tiết trước đây còn trong lịch sử Git.

## Chưa phát hành

**Thêm**

- Giao diện rà soát, so sánh hai phiên bản và trợ lý chat.
- Lab 1 và 2: khoảng tin cậy, báo cáo truy vấn trượt, chia đoạn theo điều khoản và bảng so 16 cấu hình.
- Kế hoạch cho nhóm hai người: [sản phẩm](docs/product.md), [lộ trình](docs/roadmap.md) theo mốc, [chia task](docs/tasks.md) và
  [cách làm việc](CONTRIBUTING.md).
- Lab 5: xử lý ảnh và OCR, có test. Đề cho lab 14–16.
- Nhóm gói `cv` cho các lab về ảnh.

**Đổi**

- Tab "Hỏi AI" nhập vào Trợ lý.
- Tách `clausia.api` thành package và chia giao diện theo chức năng. URL, dữ liệu trả về và lệnh chạy không đổi.
- Bỏ `docs/papers.md` và `docs/job-fit.md`. Danh sách paper chuyển sang [labs/README.md](labs/README.md).
- `/contracts/compare` trả thêm `pdf_pages`, `pages_without_text`, `previous_pages_without_text`; `/contracts/chat` thêm
  `previous_pages_without_text`. Trang scan không được so, và giờ API nói rõ điều đó.
- Lỗi 422 trả một câu tiếng Việt, không lặp lại đầu vào.
- So sánh ghép câu cũ với câu giống nó nhất, nên một câu chèn thêm không làm lệch các câu sau.

**Sửa**

- Không nhận ra số tiền bằng SGD, JPY, S$ và một số tiền tệ khác.
- Lỗi 500 khi PDF hỏng hoặc chứa ký tự không ghi được ra UTF-8.
- PDF chỉ khóa quyền in hoặc sửa bị từ chối như thể có mật khẩu.
- Gom số liệu mất hơn 30 giây với tệp có hàng chục nghìn con số.
- Chat hỏng ở lượt sau khi model viết lại câu hỏi dài hơn 500 ký tự.
- Không khớp "toà" với "tòa", và không khớp từ khóa gõ ở dạng tách dấu.
- "Tháng 5 năm 2026" bị đọc thành thời hạn 5 năm. Nhận thêm `ba mươi (30) ngày`, `5.000.000đ`, `8 phần trăm`, `2026-05-01`.
- Lệnh so model bỏ qua model trả sai định dạng ở lần gọi thử, thay vì chấm nó là sai.

## 0.2.0 — 29/12/2026

**Thêm**

- `POST /contracts/ask`: trả lời từ các đoạn truy xuất, kiểm tra từng trích dẫn với nguồn.
- `POST /contracts/chat`: trợ lý chọn chức năng theo tin nhắn rồi chạy; vẫn hoạt động bằng luật khi LLM tắt.
- `POST /contracts/review` và `POST /contracts/compare`: mục nên đọc kỹ, ngày và số tiền, khác biệt giữa hai phiên bản.
- Đo danh sách rà soát trên CUAD và đo việc chọn chức năng. Lab 13: tự train bộ chọn chức năng.
- Chế độ đặt câu hỏi trên giao diện.
- Khung đọc hợp đồng: xem PDF/TXT ngay trong trang, tô đoạn trích, phóng to, chuyển đoạn, mở tệp gốc.
- Bản đồ điều khoản: mở hợp đồng là thấy 9 điều khoản hay cần xem nằm ở đoạn nào.
- Phiếu trích dẫn: lưu các đoạn cần xem lại, rồi in hoặc chép tất cả.
- Kéo thả tệp, hợp đồng mẫu, câu hỏi gợi ý, lịch sử tra cứu trong phiên, chép trích dẫn, dừng câu hỏi.
- Gọi LLM qua API tương thích OpenAI, mặc định là Ollama trên máy.
- Đánh giá truy xuất trên CUAD, chia tập theo hợp đồng và gom hợp đồng gần trùng.
- Lab 1–4, CI, `ruff`, giấy phép Apache-2.0.

**Đổi**

- Thiết kế lại toàn bộ giao diện và logo. Thêm `pdfjs-dist` và hai font tự phục vụ (Newsreader, Geist).
- Chia package theo chức năng: `ingest`, `retrieval`, `generation`, `evaluation`.
- Dự án đổi tên từ DocAI thành Clausia; package Python là `clausia`.
- `python -m docai.evaluate` thành `python -m clausia.evaluation.run`. Một đoạn được tính là đúng theo độ phủ, không còn
  phải chứa trọn đáp án.
- `pypdf` là dependency chính. Hợp đồng vừa đọc được giữ trong bộ nhớ cho câu hỏi tiếp theo.

**Bỏ**

- `/parse/classic`, `/parse/vlm`, schema hóa đơn, `track_a`, `track_b`, mã tham khảo DocILE.

**Sửa**

- Không tìm được chữ tiếng Việt trong PDF tách dấu thành ký tự riêng.
- Tiêu đề hiển thị sai dấu tiếng Việt khi máy dùng font Georgia.

## 17/12/2026

- Thêm ContractNER và chuẩn hóa thư mục của năm dataset. Manifest ghi SHA-256 của 1.522 file.

## 16/12/2026

- Tìm điều khoản bằng BM25 trong PDF/TXT, có API, giao diện và lệnh đánh giá.
- Chuyển sang dự án một người duy trì trên nhánh `main`.

## 02–03/12/2026

- Thu phạm vi về rà soát hợp đồng, bỏ hóa đơn và biên lai.

## 11/2026

- Gộp thành package `src/clausia`, thay Dash bằng React.
