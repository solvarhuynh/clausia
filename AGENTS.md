# Hướng dẫn làm việc với DocAI

DocAI là dự án cá nhân về rà soát hợp đồng trước khi ký. Người duy trì chịu trách nhiệm từ dữ liệu, backend đến giao diện và quyết định phát hành. Mọi thay đổi đi theo một lộ trình chung. [Roadmap](docs/roadmap.md)

## Bắt đầu và bàn giao

1. Đọc README, kiến trúc, mốc liên quan trong roadmap, source và test. Chạy `git branch --show-current` và `git status --short --branch`. Bảo toàn thay đổi đang làm của người dùng.
2. Chọn một đầu ra người dùng có thể kiểm tra. Ghi cách tái hiện, kết quả kiểm tra và giới hạn thực tế. Duy trì hướng dẫn tiếng Việt UTF-8 và sửa liên kết khi di chuyển file.
3. Rà diff trước khi stage từng path. Chỉ commit hoặc push theo yêu cầu. Dự án dùng một nhánh `main`; commit và push trực tiếp lên `main` theo yêu cầu của người duy trì.

## Ranh giới kỹ thuật

- README là nơi ghi cây repo và lệnh chạy. Kiến trúc giải thích luồng dữ liệu. Roadmap ghi việc tiếp theo, còn changelog ghi việc đã thực hiện.
- Python nằm trong `src/docai/`. Import qua `docai.*`. API điều phối việc xử lý, giao diện hiển thị kết quả và nguồn. Track A (OCR/layout) và Track B (VLM) là hai phương pháp thử nghiệm. Hai track dùng `docai.shared` và độc lập với nhau.
- Khi thay đổi API/schema, người duy trì rà tương thích với caller hiện có, Python và mirror TypeScript. Ghi quyết định trước khi thay đổi API đã phát hành. Bề mặt parse cũ còn enum Invoice/Receipt và trả 501.
- Giữ nguyên văn trích dẫn và thông tin nguồn. Chỉ gắn số trang khi đọc được từ tài liệu. Người dùng đối chiếu và tự quyết định trước khi ký.

## Dữ liệu và nghiên cứu

- Giữ raw, dữ liệu đã xử lý, nhãn đã xác minh, fixture và kết quả model ở các vị trí phân biệt. Raw data, nội dung hợp đồng thật, credentials và weights nằm ngoài Git và log.
- Xác minh quyền dùng, release, annotation và tính độc lập theo hợp đồng trước benchmark. Chỉ dùng validation để chọn model, prompt và ngưỡng. Giữ test cho lần đánh giá cuối.
- Train, fine-tune, tải weights hoặc dataset, dùng API tính phí/GPU, deploy hoặc thêm framework cần task cho phép. Model/provider hiện chưa chọn.
- Dùng BASELINE cho phương pháp đã chạy trong phạm vi mô tả, SCAFFOLD cho khung chưa có runtime, PLANNED cho roadmap và NOT RUN khi chưa có phép kiểm tra. Pass trên fixture chỉ xác nhận hành vi chương trình.
