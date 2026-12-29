# Sản phẩm

Clausia giúp công ty rà soát hợp đồng trước khi ký và kiểm tra lại sau khi ký. Tài liệu này ghi khách hàng, chức năng và điều kiện để bán.
[Lộ trình](roadmap.md) · [Chia task](tasks.md) · [Kiến trúc](architecture.md)

## Khách hàng đầu tiên

Công ty Việt Nam 50–500 người, có 1–3 người phụ trách pháp chế hoặc hành chính, ký nhiều hợp đồng theo mẫu của đối tác. Đây là giả định;
cần nói chuyện với ít nhất 5 công ty trước mốc M3.

| Việc họ phải làm | Khó ở đâu |
| --- | --- |
| Đọc hợp đồng của đối tác | Dài, gấp, dễ sót điều khoản bất lợi |
| Kiểm tra theo quy định công ty | Quy định nằm trong đầu một người |
| Đối chiếu bản đã ký với bản đã duyệt | Bản đã ký là scan, phải dò bằng mắt |
| Nhớ hạn gia hạn, hạn báo trước | Nằm rải rác trong từng file |

## Ba điểm bán

1. **Đối chiếu bản scan đã ký với bản đã duyệt**, chỉ ra chỗ câu chữ bị sửa.
2. **Rà theo quy tắc của chính công ty.** Mỗi kết luận mở được đúng vị trí trong hợp đồng.
3. **Chạy trong công ty khách.** Hợp đồng không ra ngoài.

Các phần mềm hợp đồng Việt Nam tra được ngày 29/12/2026 tập trung vào ký số, duyệt và lưu trữ; chưa thấy bên nào công bố tính năng rà soát
điều khoản. Đây là lần tra nhanh, chưa phải khảo sát thị trường.

## Chức năng

Trạng thái: **Có** là người dùng bấm được; **API** là chưa có giao diện; các ô còn lại ghi mốc dự kiến.

| Nhóm | Chức năng | Trạng thái |
| --- | --- | --- |
| Tiếp nhận | PDF có lớp chữ, TXT | Có |
| | Bản scan, ảnh, DOCX | M1 |
| | Nhiều file, phụ lục gắn với hợp đồng chính | M2 |
| Đọc trang | OCR Việt–Anh | M1 |
| | Bố cục, bảng giá, chữ ký, con dấu | M3 |
| Tra cứu | Tìm điều khoản, tô trên bản gốc, phiếu trích dẫn | Có |
| | Hỏi một hợp đồng, có trích dẫn đã đối chiếu | Có, chưa thử với model thật |
| | Chatbot điều phối chức năng | API; giao diện ở M1 |
| | Hỏi cả kho hợp đồng | M5 |
| Rà soát | 14 mục nên đọc kỹ, ngày và số tiền | API; giao diện ở M1 |
| | Các bên, mã số thuế, giá trị, thời hạn | M3 |
| | Quy tắc công ty: mong muốn, chấp nhận được, phải duyệt | M3 |
| | Giải thích điều khoản bằng tiếng Việt dễ hiểu, cạnh nguyên văn | M3 |
| So sánh | Hai phiên bản có lớp chữ | API; giao diện ở M1 |
| | Bản scan đã ký với bản đã duyệt | M4 |
| Sửa | Câu thay thế từ kho mẫu đã duyệt | M4 |
| | Xuất DOCX có tracked changes | M4 |
| Quản lý | Kho hồ sơ, phiên bản | M2 |
| | Nhắc hạn, xuất `.ics`, bảng theo dõi | M5 |
| Phê duyệt | Giao việc, bình luận, duyệt | M5 |
| | Báo cáo gồm mục đã xem, trích dẫn, ghi chú | M5 |
| Doanh nghiệp | Tài khoản, vai trò, nhật ký thao tác | M2 |
| | Che thông tin cá nhân | M6 |
| Vận hành | Docker, sao lưu, xóa theo hạn, giám sát | M6 |

## Không làm

- **Ký số.** Sau này nối với nhà cung cấp có sẵn.
- **Tư vấn pháp lý.** Clausia chỉ ra chỗ cần đọc; người có chuyên môn quyết định.
- **Để AI tự chấm điểm rủi ro.** Mức rủi ro đến từ quy tắc do công ty đặt.

## Hai cách triển khai

| | Bản cho khách | Bản demo công khai |
| --- | --- | --- |
| Chạy ở | Máy chủ của khách, bằng Docker | Vercel |
| Hợp đồng | Của khách, lưu tại chỗ | Chỉ hợp đồng mẫu đã xử lý sẵn |
| Model | Ollama trong Docker, hoặc máy chủ GPU của khách | AI Gateway |

## Điều kiện để bán

- [ ] Một công ty dùng thử trên máy của họ và cho phép dùng kết quả đo bằng văn bản.
- [ ] Có số đo trên hợp đồng tiếng Việt cho mọi chức năng được quảng cáo.
- [ ] Hai công ty trên cùng hệ thống không thấy dữ liệu của nhau; có nhật ký và xóa được dữ liệu theo yêu cầu.
- [ ] Người có chuyên môn pháp lý duyệt quy tắc mẫu và câu thay thế.
- [ ] Luật sư xác nhận nghĩa vụ theo Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15, nhất là khi dùng nền tảng ở nước ngoài.
- [ ] Trang và Nghĩa thống nhất bằng văn bản về sở hữu, chia doanh thu và giấy phép. Apache-2.0 hiện cho phép bất kỳ ai dùng lại, kể cả để bán.
- [ ] Không có dataset, model hay thư viện cấm dùng thương mại trong bản giao cho khách. [Giấy phép model](models.md)
