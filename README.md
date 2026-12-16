<p align="center">
  <img src="frontend/assets/banner.svg" alt="DocAI" width="60%">
</p>

<p align="center"><strong>Trợ lý rà soát hợp đồng trước khi ký</strong></p>

<p align="center">
  <img alt="Frontend: React" src="https://img.shields.io/badge/Frontend-React-149eca?logo=react&amp;logoColor=white">
  <img alt="Language: TypeScript" src="https://img.shields.io/badge/Language-TypeScript-3178c6?logo=typescript&amp;logoColor=white">
  <img alt="Backend: Python 3.10+" src="https://img.shields.io/badge/Backend-Python%203.10%2B-3776ab?logo=python&amp;logoColor=white">
  <img alt="API: FastAPI" src="https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&amp;logoColor=white">
</p>

## Tìm điều khoản trong hợp đồng

DocAI giúp người đọc tìm lại câu chữ cần kiểm tra trước khi ký. Chọn một hợp đồng, nhập cụm từ như `governing law` hoặc `thời hạn báo trước`, rồi mở trích đoạn trong ngữ cảnh. Kết quả PDF có liên kết đến trang gốc. TXT hiển thị vị trí ký tự.

Bản hiện tại chạy cục bộ trên CPU. BM25 xếp hạng đoạn theo từ trong truy vấn. PDF cần có lớp văn bản. Với PDF hỗn hợp, giao diện liệt kê trang cần OCR. Các hướng thử OCR/VLM và đánh giá trên hợp đồng thật được ghi trong [lộ trình](docs/roadmap.md).

## Chạy cục bộ

Cần Python 3.10+, Node.js 18+ và npm. Mở PowerShell tại thư mục gốc.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[api,dev]"
.\.venv\Scripts\python -m uvicorn docai.api:app --host 127.0.0.1 --port 8000
```

Mở terminal thứ hai cho giao diện.

```powershell
cd frontend
npm ci
npm run dev
```

Mở [DocAI cục bộ](http://localhost:5173), chọn [hợp đồng minh họa](examples/contract.txt) rồi tìm `governing law`. Với API, gửi multipart `file` và `query` tới `POST /contracts/search`. [OpenAPI cục bộ](http://127.0.0.1:8000/docs)

## Đánh giá truy xuất

```powershell
.\.venv\Scripts\python -m docai.evaluate examples/retrieval.jsonl --k 5
.\.venv\Scripts\python -m pytest -q
```

Hai câu hỏi minh họa kiểm tra cách chạy. Để đo chất lượng, thay bằng manifest validation đã kiểm tra. Mỗi dòng JSON gồm `case_id`, `document` (đường dẫn tương đối dưới thư mục manifest), `query`, `evidence`. Mỗi evidence gồm `page_number` (PDF từ 1, TXT dùng `null`), `start` tính từ 0 và `text` nguyên văn. Mảng rỗng biểu thị câu hỏi được xác nhận là vô đáp án. Báo cáo in ra thứ hạng đầu tiên chứa trọn một span, Hit@k, MRR@k, số câu vô đáp án vẫn có kết quả và SHA-256 của đầu vào.

## Datasets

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
src/docai/      API, đọc tài liệu, tìm đoạn, đánh giá, schema và thử nghiệm OCR/VLM
frontend/       Giao diện tải hợp đồng và mở trích dẫn
tests/          Kiểm tra API, tìm kiếm, phép đo và schema
examples/       Hợp đồng tự viết và hai câu hỏi để chạy thử
data/           Dữ liệu nguồn và dữ liệu đã xử lý trên máy
docs/           Kiến trúc, roadmap cá nhân, JD mục tiêu và nghiên cứu
```

[Kiến trúc](docs/architecture.md) · [JD mục tiêu](docs/job-fit.md) · [Lộ trình](docs/roadmap.md) · [Papers](docs/papers.md)
