# Lộ trình

Clausia vừa là sản phẩm để bán cho công ty, vừa là nơi hai người học CV, NLP, LLM và RAG qua việc thật.
[Chia task](tasks.md) · [Chức năng và trạng thái](product.md) · [Các lab](../labs/README.md) · [Kết quả đã đo](results.md)

## Các mốc

Không đặt ngày. Qua mốc khi demo được và có số đo trong [results.md](results.md).

| Mốc | Người dùng có thêm | Qua mốc khi |
| --- | --- | --- |
| [M1. Đo thật](tasks.md#m1-đo-thật) | Đọc bản scan và DOCX; bấm được rà soát, so sánh, chat | Tải bản scan lên, tìm và hỏi được, có số đo |
| [M2. Hồ sơ](tasks.md#m2-hồ-sơ) | Tài khoản, kho hồ sơ, phiên bản | Hai công ty thử không thấy dữ liệu của nhau |
| [M3. Rà theo quy tắc](tasks.md#m3-rà-theo-quy-tắc) | Quy tắc của công ty; bảng giá, chữ ký, con dấu | Báo đúng chỗ lệch trên bộ tiếng Việt đã gán nhãn |
| [M4. Đối chiếu bản ký](tasks.md#m4-đối-chiếu-bản-ký) | So bản scan đã ký với bản đã duyệt; đề xuất câu sửa | Tìm được con số bị sửa trong bản scan, biết tỷ lệ báo nhầm |
| [M5. Quy trình](tasks.md#m5-quy-trình) | Phê duyệt, nhắc hạn, báo cáo, hỏi cả kho | Một hợp đồng đi từ tải lên tới duyệt mà không cần công cụ khác |
| [M6. Bán thử](tasks.md#m6-bán-thử) | Bản cài bằng Docker, web demo | Một công ty dùng thử trên máy của họ |
| [M7. Mở rộng](tasks.md#m7-mở-rộng) | VLM, model tự fine-tune, đối chiếu luật | Mỗi phần thắng cách cũ trên cùng tập đo |

## Quy tắc thí nghiệm

- Dùng validation để chọn. Mở test một lần, sau khi chốt cấu hình.
- Đổi một thứ mỗi lần, so trên cùng hợp đồng và cùng k.
- Hỏi trước khi chạy GPU: ghi loại GPU, thời gian ước tính và giới hạn chi phí.
