# Cùng làm Clausia

## Cài đặt

Cần Git, Python 3.10+ (nhóm đang dùng 3.12), Node.js 18+ và npm. Trên Windows, mở PowerShell tại thư mục muốn chứa repo:

```powershell
git clone https://github.com/solvarhuynh/clausia.git
cd clausia
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[api,dev]"
.\.venv\Scripts\python -m pytest -q
cd frontend
npm ci
npm run build
```

Thêm `ml` cho lab về model, `cv` cho lab về ảnh, ví dụ `".[api,dev,cv]"`. Cách mở ứng dụng nằm trong [README](README.md).

`GUIDE.md` và các dataset nằm ngoài Git, nên phải nhận riêng. Đặt dataset theo [cây thư mục](data/raw/README.md).

## Nhánh

| Nhánh | Ai push | Dùng cho |
| --- | --- | --- |
| `nghia-nlp` | Nghĩa | NLP, LLM và phần Nghĩa phụ trách |
| `trang-cv` | Trang | CV, xử lý tài liệu và phần Trang phụ trách |
| `main` | Không push thẳng, chỉ merge PR | Bản chạy được của cả hai |

Lần đầu, lấy nhánh của mình về (Trang thay bằng `trang-cv`):

```powershell
git fetch
git switch nghia-nlp
```

Đọc và chạy thử code của người kia mà không ảnh hưởng nhánh của mình. Commit việc đang làm trước khi chuyển nhánh:

```powershell
git fetch
git switch trang-cv
git pull
git switch nghia-nlp
```

Muốn dùng code của người kia thì chờ PR của họ vào `main` rồi cập nhật từ `main`. Merge thẳng `trang-cv` vào `nghia-nlp` vẫn được khi cần
gấp, nhưng PR sau đó sẽ lẫn cả commit của người kia. Không force push lên ba nhánh này.

## Một việc từ đầu đến cuối

1. Chọn việc trong [chia task](docs/tasks.md), tạo GitHub Issue và gán cho mình.
2. Cập nhật nhánh của mình từ `main` mới nhất trước khi bắt đầu:

   ```powershell
   git switch trang-cv
   git pull
   git fetch
   git merge origin/main
   ```

3. Commit nhỏ, theo dạng đang dùng: `feat(ingest): read DOCX files`, `fix(review): ...`, `docs: ...`.
4. Trước khi mở PR, chạy:

   ```powershell
   .\.venv\Scripts\ruff check .
   .\.venv\Scripts\ruff format --check .
   .\.venv\Scripts\python -m pytest -q
   npm --prefix frontend run build
   ```

5. Push rồi mở PR từ nhánh của mình vào `main` ngay khi xong một việc, nên dưới khoảng 400 dòng. Người kia review; CI phải xanh mới merge.
6. Khi merge, chọn **Create a merge commit** và giữ lại nhánh. Squash làm nhánh dài hạn xung đột với chính code cũ của nó.
7. Ghi điều học được vào [ghi chép](#ghi-chép-để-học-từ-nhau).

Chưa merge PR trước mà đã push việc tiếp theo thì việc đó sẽ lẫn vào PR đang mở. Khi ấy tạo nhánh ngắn từ `main`, ví dụ `trang-docx`.

## Ghi chép để học từ nhau

Mỗi người ghi vào file của mình nên không bị xung đột: [Nghĩa](docs/notes/nghia.md), [Trang](docs/notes/trang.md). Viết trong cùng PR với
việc vừa làm. Khi review, đọc ghi chép trước rồi mới đọc code. Số đo vẫn nằm trong [kết quả](docs/results.md).

## Sửa phần của người kia

Người phụ trách từng module và từng phần giao diện nằm trong [chia task](docs/tasks.md). Muốn sửa phần của người kia thì nhắn trước, hoặc để
họ sửa.

## Sửa kiểu dữ liệu dùng chung

`src/clausia/types.py` là hợp đồng giữa hai người.

1. Mở PR riêng từ một nhánh ngắn, chỉ chứa thay đổi kiểu dữ liệu, `frontend/src/types/contract.ts` và test.
2. Thêm trường mới có giá trị mặc định để code cũ vẫn chạy. Muốn đổi tên hoặc bỏ trường thì cả hai cùng sửa.
3. Ghi lý do vào phần quyết định trong [kiến trúc](docs/architecture.md).

## Review

Người review tải nhánh về và chạy thử, không chỉ đọc diff. Với lab, hỏi ít nhất hai câu phỏng vấn trong đề. Kết quả đo phải có lệnh chạy
lại được, và nói rõ dùng validation hay test.

## Không bao giờ đưa vào Git

Hợp đồng thật, dataset, weights, `.env`, khóa API và `GUIDE.md`. Cũng không chép nội dung hợp đồng vào Issue, PR, log hoặc ảnh chụp màn hình;
hãy dùng [hợp đồng mẫu](examples/contract.txt). Lỡ đẩy khóa API lên thì thu hồi khóa ngay, vì xóa commit là chưa đủ.
