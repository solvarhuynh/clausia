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

## Một việc từ đầu đến cuối

1. Chọn việc trong [chia task](docs/tasks.md), tạo GitHub Issue và gán cho mình.
2. Tạo nhánh `ten/viec` từ `main` mới nhất:

   ```powershell
   git switch main
   git pull
   git switch -c trang/lab-5-ocr
   ```

3. Commit nhỏ, theo dạng đang dùng: `feat(ingest): read DOCX files`, `fix(review): ...`, `docs: ...`.
4. Trước khi mở PR, chạy:

   ```powershell
   .\.venv\Scripts\ruff check .
   .\.venv\Scripts\ruff format --check .
   .\.venv\Scripts\python -m pytest -q
   npm --prefix frontend run build
   ```

5. Mở PR, mỗi PR một việc và nên dưới khoảng 400 dòng. Người kia review; CI phải xanh mới merge.

Nhánh sống quá ba ngày thì cập nhật từ `main` mỗi ngày, hoặc tách nhỏ hơn.

## Sửa phần của người kia

Người phụ trách từng module và từng phần giao diện nằm trong [chia task](docs/tasks.md). Muốn sửa phần của người kia thì nhắn trước, hoặc để
họ sửa.

## Sửa kiểu dữ liệu dùng chung

`src/clausia/types.py` là hợp đồng giữa hai người.

1. Mở PR riêng, chỉ chứa thay đổi kiểu dữ liệu, `frontend/src/types/contract.ts` và test.
2. Thêm trường mới có giá trị mặc định để code cũ vẫn chạy. Muốn đổi tên hoặc bỏ trường thì cả hai cùng sửa.
3. Ghi lý do vào phần quyết định trong [kiến trúc](docs/architecture.md).

## Review

Người review tải nhánh về và chạy thử, không chỉ đọc diff. Với lab, hỏi ít nhất hai câu phỏng vấn trong đề. Kết quả đo phải có lệnh chạy
lại được, và nói rõ dùng validation hay test.

## Không bao giờ đưa vào Git

Hợp đồng thật, dataset, weights, `.env`, khóa API và `GUIDE.md`. Cũng không chép nội dung hợp đồng vào Issue, PR, log hoặc ảnh chụp màn hình;
hãy dùng [hợp đồng mẫu](examples/contract.txt). Lỡ đẩy khóa API lên thì thu hồi khóa ngay, vì xóa commit là chưa đủ.
