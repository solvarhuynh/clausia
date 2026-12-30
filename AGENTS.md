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

## Khi sửa

- Xác định input, output, phạm vi và điều kiện hoàn thành. Chỉ hỏi lại khi câu trả lời làm đổi hướng làm; còn lại chọn phương án hợp lý và nêu
  giả định.
- Chỉ đổi những gì yêu cầu cần đến. Không tiện tay refactor, đổi format hay thêm tính năng. Thấy vấn đề ngoài phạm vi thì báo lại.
- Theo quy ước có sẵn. Không thêm dependency hoặc lớp trừu tượng khi chưa thật sự cần.
- Đặt tên file và thư mục theo chức năng, tránh `final_v2`, `new`, `test3`, tên lần thử hoặc viết tắt khó hiểu. Không tạo thư mục rỗng.
- Trước khi xóa, đổi tên hoặc di chuyển, tìm mọi nơi đang dùng: import, lệnh, cấu hình, script, CI và tài liệu. Cập nhật hết trong cùng lượt.
- Tài liệu chỉ ghi lệnh và tùy chọn đã kiểm tra là tồn tại.
- Hỏi trước khi phá vỡ tương thích của schema, API hoặc định dạng mà bên ngoài phụ thuộc.
- Không sửa tay file sinh tự động hoặc dữ liệu nguồn. Sửa bước tạo ra nó rồi sinh lại.
- Không để file tạm, log, code thử nghiệm hoặc code chết trong phần bàn giao.

## An toàn

- Hỏi trước khi làm việc khó hoàn tác hoặc ảnh hưởng ra ngoài: xóa dữ liệu, ghi đè bản gốc, force push, gửi dữ liệu ra dịch vụ ngoài. Việc đã
  được cho phép rõ ràng thì không hỏi lại, nhưng không vượt phạm vi đó.
- Không đưa mật khẩu, token, khóa API hoặc dữ liệu riêng tư vào code, log hay commit.

## Xác minh và báo cáo

- Sau khi kiểm tra, xem lại `git diff` và `git status`. Không lặp lại kiểm tra không giúp ra thêm quyết định nào.
- Không nói "đã xong", "đã sửa" hay "nhanh hơn" khi chưa có bằng chứng. Phân biệt điều đã đo, điều suy luận và điều chưa biết.
- Báo cáo ngắn: file đã đổi, việc đã xác minh và kết quả, việc thất bại hoặc bỏ qua, giới hạn và bước còn lại.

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
- Mỗi con số đi kèm metric, cách tính, tập dữ liệu và cách chia. Không trộn kết quả validation với test, hay một fold đơn lẻ với kết quả tổng.
- Gom mẫu trùng hoặc gần trùng vào cùng một nhóm trước khi chia. Đáp án chuẩn chỉ mở ở bước chấm điểm và chẩn đoán.
- So sánh trên cùng mẫu, đầu vào, cách chia và cách chấm. Báo kết quả tổng, từng fold nếu có, và độ bất định, ví dụ paired bootstrap theo hợp
  đồng.
- Đặt tiêu chí chấp nhận và điều kiện dừng trước khi chạy. Thắng trên benchmark nội bộ không bảo đảm kết quả thực tế.
- Không dùng checkpoint, cache, index hoặc dự đoán cũ khi chưa xác minh chúng khớp dữ liệu, model và cấu hình hiện tại.
- Ghi đủ để tái lập: phiên bản hoặc hash của code, dữ liệu, model và cấu hình; seed; thời gian; chi phí; kết quả.
- Tác vụ dài phải lưu checkpoint định kỳ. Chỉ chạy tiếp khi input, model, cấu hình và đầu ra dở dang đều khớp.
- Thử trên mẫu nhỏ trước khi chạy toàn bộ.

## Viết sổ kinh nghiệm

Sổ kinh nghiệm là [docs/notes/nghia.md](docs/notes/nghia.md) của Nghĩa và [docs/notes/trang.md](docs/notes/trang.md) của Trang.

5. Mục tiêu: người chưa làm phần đó đọc một lần là hiểu vì sao, và tự giải thích lại được.
6. Chỉ viết điều đáng học: kết quả khác dự đoán, lỗi có thể gặp lại, quyết định có đánh đổi, khái niệm khó. Không chép nhật ký công việc.
7. Mỗi bài một ý, 150–350 từ. Tiêu đề nói luôn bài học hoặc câu hỏi.
8. Bài sự cố: chuyện gì xảy ra, kèm số → vì sao, từng bước → đã xử lý và kiểm tra thế nào → lần sau làm gì cụ thể.
9. Bài khái niệm: trả lời ngắn → ví dụ số nhỏ tính tay → số liệu thật trong repo → chỗ dễ nhầm → câu tự thử có đáp án.
10. Giải thích thuật ngữ ở lần đầu dùng. Bỏ mục không có nội dung.
11. Số liệu lấy từ repo và ghi nguồn. Tách điều đã đo, điều suy luận và điều chưa biết. Ghi cả cách đã thử mà thất bại.
12. Quá ngắn là khi người đọc phải hỏi "vì sao?"; quá dài là khi bỏ một đoạn mà vẫn hiểu.
13. Thêm bài mới, không ghi đè bài cũ.

## Thông tin riêng của repo

- **Mục tiêu:** giúp công ty rà soát hợp đồng trước khi ký và kiểm tra lại sau khi ký. [Sản phẩm](docs/product.md)
- **Cấu trúc:** `src/clausia/` là backend, `frontend/` là giao diện React, `labs/` là đề và test để tự làm, `tests/` là test chính, `examples/` là
  dữ liệu mẫu, `data/raw/` là kiểm kê và dataset. Trách nhiệm từng module nằm trong [kiến trúc](docs/architecture.md).
- **Lệnh** (PowerShell, tại thư mục gốc):

  ```powershell
  .\.venv\Scripts\python -m pip install -e ".[api,dev]"
  npm --prefix frontend ci
  .\.venv\Scripts\python -m uvicorn clausia.api:app --host 127.0.0.1 --port 8000
  npm --prefix frontend run dev
  .\.venv\Scripts\ruff check .
  .\.venv\Scripts\ruff format --check .
  .\.venv\Scripts\python -m pytest -q
  npm --prefix frontend run build
  ```

- **Hỏi trước khi đổi:** `clausia.api:app`; các route `/health` và `/contracts/{search,ask,review,compare,chat}`; kiểu dữ liệu trong `types.py`;
  lỗi dạng `{"detail": "..."}`; offset `[start, end)` theo ký tự Unicode trên văn bản NFC; số trang PDF tính từ 1.
- **Không sửa trực tiếp:** `data/raw/datasets/`, `frontend/dist/`, `runs/`, test trong `labs/`. `frontend/package-lock.json` chỉ đổi qua npm.
  Cách sinh lại `data/raw/manifest.csv`: chưa rõ, repo không có script.
- **Công nghệ:** Python 3.10+, FastAPI, React, TypeScript, Vite. LLM gọi qua API tương thích OpenAI, mặc định là Ollama trên máy. Modal chỉ dùng để
  fine-tune. Chưa model nào được chọn chính thức; xem [cách chọn và giấy phép cần tránh](docs/models.md).
- **Tài nguyên:** máy đang dùng để đo có Ryzen 7 7840HS và 28 GB RAM. Mỗi hợp đồng tối đa 8 MiB, 200 trang PDF hoặc một triệu ký tự. Cấu hình máy của Trang
  và ngân sách tiền cho GPU hoặc API: chưa rõ, phải hỏi trước khi chạy.
- **Trạng thái và ưu tiên:** đang ở mốc M1, đo thật. Thứ tự nằm trong [lộ trình](docs/roadmap.md) và [chia task](docs/tasks.md).
