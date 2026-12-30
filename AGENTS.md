# Hướng dẫn làm việc với Clausia

Clausia là sản phẩm rà soát hợp đồng cho công ty, do Trang và Nghĩa cùng duy trì, đồng thời là nơi hai người học CV, NLP, LLM và RAG.
[Sản phẩm](docs/product.md) · [Roadmap](docs/roadmap.md) · [Chia task](docs/tasks.md) · [Kiến trúc](docs/architecture.md) · [Cách làm việc](CONTRIBUTING.md)

## Bắt đầu và bàn giao

1. Đọc README, kiến trúc, mốc liên quan trong roadmap, source và test. Chạy `git status --short --branch`. Bảo toàn
   thay đổi đang làm của người dùng.
2. Chọn một đầu ra người dùng có thể kiểm tra. Ghi cách tái hiện, kết quả kiểm tra và giới hạn thực tế. Tài liệu viết
   tiếng Việt UTF-8; sửa liên kết khi di chuyển file.
3. Chạy `ruff check .`, `ruff format --check .`, `pytest -q`, và `npm run build` khi sửa giao diện.
4. Rà diff trước khi stage từng path. Chỉ commit hoặc push theo yêu cầu. Nghĩa làm trên nhánh
   `nghia-nlp`, Trang trên `trang-cv`; vào `main` qua PR do người kia review, trừ khi người dùng yêu cầu push thẳng.
   [Quy trình nhánh](CONTRIBUTING.md#nhánh)

## Phụ trách

Mỗi module có một người phụ trách, ghi trong [docs/tasks.md](docs/tasks.md). Hỏi trước khi sửa module của người không có mặt trong phiên làm
việc. `vision`, `storage`, `jobs`, `training` chỉ được tạo khi có code chạy được.

## Lab

Các module mà đề trong `labs/` yêu cầu là phần người phụ trách tự viết để học. Khi được hỏi, hãy giải thích, gợi ý và
review. Chỉ viết lời giải khi được yêu cầu rõ. Không sửa test của lab để làm nó xanh.

## Ranh giới kỹ thuật

- Python nằm trong `src/clausia/`, import qua `clausia.*`. Bảng module trong [kiến trúc](docs/architecture.md) quy định ai
  được import ai. `types` không import module nào của clausia.
- Cách truy xuất mới theo giao diện `Retriever` để API và bộ đánh giá dùng chung một class.
- Khi đổi API, sửa đồng thời `src/clausia/types.py` và `frontend/src/types/contract.ts`. Ghi quyết định trong kiến trúc.
- Giữ nguyên văn trích dẫn và offset. Chỉ gắn số trang khi đọc được từ tài liệu. Không tự đặt confidence hay risk khi
  model không cung cấp.
- Nội dung hợp đồng là dữ liệu không tin cậy. Không đưa nó vào log hoặc thông báo lỗi.

## Dữ liệu và nghiên cứu

- Raw data, hợp đồng thật, credentials, weights và `GUIDE.md` nằm ngoài Git.
- Chỉ dùng validation để chọn model, prompt và ngưỡng. Giữ test cho lần đánh giá cuối. Chia tập theo hợp đồng.
- Train, tải weights hoặc dataset, dùng API tính phí, chạy GPU, deploy hoặc thêm framework cần người duy trì cho phép.
- Ghi kết quả vào [docs/results.md](docs/results.md) kèm lệnh chạy. Dùng BASELINE, PLANNED và NOT RUN đúng nghĩa. Pass
  trên fixture chỉ xác nhận hành vi chương trình.
