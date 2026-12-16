# Lộ trình cá nhân

Mục tiêu ứng tuyển chính là Applied AI Engineer xây sản phẩm tìm và đối chiếu thông tin trong tài liệu pháp lý. Một người duy trì toàn bộ luồng. Mỗi mốc có sản phẩm chạy được hoặc quyết định thực nghiệm có bằng chứng. [JD và lý do chọn phạm vi](job-fit.md)

### 1. Tra cứu điều khoản có nguồn · BASELINE

Người dùng tìm trên một hợp đồng PDF có lớp chữ hoặc TXT. BM25 trả trích đoạn và trang PDF hoặc vị trí trong TXT. Bộ đánh giá chạy cùng phương pháp với API. Fixture trong repo chỉ phục vụ kiểm tra luồng. [Kiến trúc](architecture.md)

### 2. Tạo tập đánh giá nhỏ · PLANNED

- Bắt đầu từ câu hỏi người đọc thực sự đặt trước khi ký, chẳng hạn quyền chấm dứt, thời hạn báo trước và luật áp dụng. Giữ cả truy vấn diễn đạt khác từ trong hợp đồng và truy vấn không có đáp án.
- Với CUAD, ghi nguồn, phiên bản, quyền dùng và checksum cục bộ. Rà offset và khoảng trắng của từng span. Nhãn CUAD theo văn bản cần được đối chiếu với trang PDF trước khi đánh giá dẫn trang.
- Lập manifest train/validation/test theo **hợp đồng** và kiểm tra hợp đồng trùng hoặc gần trùng giữa các tập. Chỉ phát hành số liệu khi từng câu hỏi và nguồn đáp án đã được kiểm tra.
- Đầu ra là một tập validation có truy nguồn và báo cáo BM25 có mẫu số, Hit@5, MRR@5, số câu vô đáp án vẫn trả đoạn, lỗi theo loại điều khoản và độ trễ đo trên cấu hình máy đã ghi. Ghi mã commit, phiên bản thư viện và hash dữ liệu để tái lập.

### 3. So sánh một cải tiến ML/DL · PLANNED

Dùng lỗi thực tế ở mốc 2 để chọn thí nghiệm. Nếu baseline hụt câu hỏi đồng nghĩa, so BM25 với một bi-encoder hoặc thêm cross-encoder xếp hạng lại. Dùng cùng hợp đồng, tập câu hỏi, quy tắc khớp và ngân sách top-k. Nếu lỗi đến từ lớp chữ của PDF scan, thử OCR của Track A trên tập trang có bản chép được kiểm tra. Track B là lựa chọn cho lỗi cần đọc bố cục hoặc hình ảnh. Chốt model sau khi xét license, tài nguyên và kết quả validation.

Đầu ra là bảng so sánh mức cải thiện, độ trễ và ví dụ lỗi còn lại. Xét ensemble hoặc QLoRA khi baseline đơn và phân tích lỗi cho thấy có lợi. Dùng test đã khóa một lần sau khi chốt cấu hình.

### 4. Hồ sơ ứng tuyển · PLANNED

Chuẩn bị demo một hợp đồng được phép công khai, cho thấy truy vấn, trích dẫn và thao tác mở trang. Đính kèm lệnh tái lập cùng một ví dụ tìm sai và cách phát hiện. Nêu rõ phần mình tự làm, lựa chọn kỹ thuật và phạm vi đã đo.
