<p align="center">
  <img src="frontend/assets/clausia.gif" alt="Clausia" width="60%">
</p>

<p align="center"><strong>Trợ lý rà soát hợp đồng trước khi ký</strong></p>

<p align="center">
  <img alt="Frontend: React" src="https://img.shields.io/badge/Frontend-React-149eca?logo=react&amp;logoColor=white">
  <img alt="Language: TypeScript" src="https://img.shields.io/badge/Language-TypeScript-3178c6?logo=typescript&amp;logoColor=white">
  <img alt="Backend: Python 3.10+" src="https://img.shields.io/badge/Backend-Python%203.10%2B-3776ab?logo=python&amp;logoColor=white">
  <img alt="API: FastAPI" src="https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&amp;logoColor=white">
</p>

Clausia giúp người sắp ký hợp đồng tìm đúng điều khoản cần đọc và đối chiếu ngay trên bản gốc. Mỗi kết quả đi kèm đoạn
trích nguyên văn và vị trí trong hợp đồng. Mặc định, hợp đồng được xử lý trên máy của bạn.

> Clausia hỗ trợ việc đọc, không thay tư vấn pháp lý.

## Giao diện

![Màn hình tra cứu: điều khoản chấm dứt được tô trên hợp đồng mẫu](frontend/assets/workspace.png)

<details>
<summary>Rà soát, so sánh và màn hình bắt đầu</summary>

![Rà soát: các mục nên đọc kỹ, mục giới hạn trách nhiệm đang mở](frontend/assets/review.png)

![So sánh: phí và số ngày báo trước đã đổi so với bản trước](frontend/assets/compare.png)

![Màn hình bắt đầu: chọn hợp đồng hoặc dùng bản mẫu](frontend/assets/start.png)

</details>

## Chức năng

| Chức năng | Mô tả | Trạng thái |
| --- | --- | --- |
| Tìm điều khoản | Tìm theo từ khóa hoặc 9 điều khoản có sẵn, tô đoạn khớp trên PDF/TXT | Dùng được |
| Phiếu trích dẫn | Lưu các đoạn cần xem lại, rồi in hoặc chép | Dùng được |
| Rà soát | Liệt kê mục nên đọc kỹ, ngày, số tiền và thời hạn; bấm vào là tới đúng chỗ | Dùng được |
| So sánh | Chỉ ra từng câu đã sửa, thêm hoặc bỏ so với phiên bản trước | Dùng được |
| Trợ lý | Chọn chức năng theo tin nhắn; trả lời kèm trích dẫn đã đối chiếu, không khớp thì giữ câu trả lời lại | Cần Ollama để trả lời câu hỏi, chưa thử với model thật |
| Đọc PDF scan | Nhận dạng chữ trên trang ảnh | Chưa hỗ trợ |

Tìm kiếm BM25 đạt Hit@5 0,49 trên tập validation của CUAD. [Kết quả và cách đo](docs/results.md)

## Bắt đầu

Cần Python 3.10+, Node.js 18+ và npm. Mở PowerShell tại thư mục gốc và chạy backend:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[api,dev]"
.\.venv\Scripts\python -m uvicorn clausia.api:app --host 127.0.0.1 --port 8000
```

Mở terminal thứ hai cho giao diện:

```powershell
cd frontend
npm ci
npm run dev
```

Mở <http://localhost:5173>, bấm **Dùng bản mẫu** rồi chọn **Chấm dứt**. Tài liệu API nằm ở <http://127.0.0.1:8000/docs>.

Để **Trợ lý** trả lời câu hỏi, cài [Ollama](https://ollama.com/download) rồi chạy `ollama pull qwen3.5:4b`.
[Hướng dẫn chạy model](docs/running-llm.md)

## Kiểm tra

```powershell
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\ruff check .
```

## Dữ liệu

| STT | Dataset | Nội dung |
| --- | --- | --- |
| 1 | [CUAD v1](https://huggingface.co/datasets/theatticusproject/cuad/tree/main/CUAD_v1) | Hợp đồng thương mại tiếng Anh với 41 nhóm điều khoản. |
| 2 | [ACORD](https://www.atticusprojectai.org/acord) | Truy vấn, đoạn điều khoản và điểm liên quan cho nghiên cứu xếp hạng. |
| 3 | [ContractNLI](https://stanfordnlp.github.io/contract-nli/) | Thỏa thuận bảo mật, nhãn suy luận và trích đoạn bằng chứng. |
| 4 | [MAUD v1](https://www.atticusprojectai.org/maud) | Hợp đồng sáp nhập, câu hỏi và nhãn đọc hiểu. |
| 5 | [ContractNER](https://huggingface.co/datasets/agilelab-org/ContractNER_Dataset) | 3.399 đoạn hợp đồng tiếng Anh, gán nhãn 18 loại thực thể. |

Dữ liệu tải về nằm ngoài Git. [Cấu trúc dữ liệu cục bộ](data/raw/README.md)

## Cấu trúc repo

```text
clausia/
├── src/clausia/
│   ├── ingest/       # Đọc PDF/TXT, chia đoạn
│   ├── retrieval/    # Xếp hạng đoạn
│   ├── generation/   # Gọi LLM, kiểm tra trích dẫn
│   ├── review/       # Rà soát, so sánh phiên bản
│   ├── assistant/    # Trợ lý chat
│   ├── evaluation/   # Đo chất lượng
│   └── api/          # FastAPI
├── frontend/         # Giao diện React
├── labs/             # Đề và test tự làm
├── tests/            # Test
├── examples/         # Dữ liệu mẫu
├── data/             # Dataset, ngoài Git
└── docs/             # Tài liệu
```

## Tài liệu

- [Sản phẩm](docs/product.md), [lộ trình](docs/roadmap.md) và [kiến trúc](docs/architecture.md)
- [Chia task](docs/tasks.md) và [cách làm việc trong nhóm](CONTRIBUTING.md)
- [Kết quả đo](docs/results.md), [chọn model](docs/models.md) và [dữ liệu còn thiếu](docs/data-gaps.md)
- [Các lab](labs/README.md) và paper theo từng lab
- Ghi chép kinh nghiệm của [Nghĩa](docs/notes/nghia.md) và [Trang](docs/notes/trang.md)

## Thành viên

- Nguyễn Thị Kiều Trang
- Huỳnh Trung Nghĩa

## Giấy phép

[Apache-2.0](LICENSE)
