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

## Clausia làm gì

Clausia giúp bạn đọc lại hợp đồng trước khi ký. Tải lên một PDF hoặc TXT rồi:

- **Tìm từ khóa** như `governing law` để xem các đoạn liên quan, được tô ngay trên trang hợp đồng.
- **Đặt câu hỏi** như "How much notice is required to terminate?". Câu trả lời đi kèm trích dẫn đã đối chiếu với hợp
  đồng; nếu không trích dẫn nào khớp, Clausia giữ câu trả lời lại.

Clausia hỗ trợ việc đọc, không thay tư vấn pháp lý.

| Phần | Trạng thái |
| --- | --- |
| Tìm kiếm BM25 | Chạy cục bộ trên CPU. Hit@5 0,49 trên CUAD validation ([cách đo](docs/results.md)) |
| Hỏi đáp | Cần Ollama trên máy. Code đã có, chưa thử với model thật |
| Rà soát, so sánh hai phiên bản | API chạy được, không cần LLM ([kết quả đo](docs/results.md)). Chưa có giao diện |
| Trợ lý chat | API tự chọn chức năng theo tin nhắn. Chưa có giao diện, chưa thử với model thật |
| PDF scan | Chưa hỗ trợ; giao diện báo các trang cần OCR |
| Embedding, rerank, OCR, fine-tune | Đang làm qua [các lab](labs/README.md) |

## Chạy cục bộ

Cần Python 3.10+, Node.js 18+ và npm. Mở PowerShell tại thư mục gốc.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[api,dev]"
.\.venv\Scripts\python -m uvicorn clausia.api:app --host 127.0.0.1 --port 8000
```

Mở terminal thứ hai cho giao diện.

```powershell
cd frontend
npm ci
npm run dev
```

Mở [Clausia cục bộ](http://localhost:5173), bấm **Dùng bản mẫu** rồi chọn **Luật áp dụng**.
Tài liệu API nằm ở [OpenAPI cục bộ](http://127.0.0.1:8000/docs).

Để bật hỏi đáp, cài [Ollama](https://ollama.com/download) rồi chạy `ollama pull qwen3.5:4b`. Xem thêm [cách chạy và huấn luyện
model](docs/running-llm.md).

## Kiểm tra và đánh giá

```powershell
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\ruff check .
.\.venv\Scripts\python -m clausia.evaluation.cuad --split validation --k 5
.\.venv\Scripts\python -m clausia.evaluation.run examples/retrieval.jsonl --k 5
```

Lệnh thứ ba cần dataset CUAD trên máy. Lệnh cuối đánh giá trên manifest của riêng bạn: mỗi dòng JSON gồm `case_id`,
`document`, `query` và `evidence`. Mỗi evidence có `page_number` (PDF từ 1, TXT dùng `null`), `start` tính từ 0 và
`text` nguyên văn. Mảng rỗng nghĩa là câu hỏi không có đáp án.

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
src/clausia/
  ingest/       Đọc PDF/TXT, chia đoạn
  retrieval/    Xếp hạng đoạn
  generation/   Gọi LLM, kiểm tra trích dẫn
  review/       Mục nên đọc kỹ, ngày và số tiền, so hai phiên bản
  assistant/    Trợ lý chat: chọn chức năng rồi chạy
  evaluation/   Metric, đánh giá trên CUAD, đo trợ lý chat
  api.py        FastAPI
frontend/       Giao diện React
labs/           Đề và test để tự làm từng phần
tests/          Test của phần đã hoàn thành
examples/       Hợp đồng tự viết và câu hỏi mẫu
data/           Dữ liệu trên máy, ngoài Git
docs/           Kiến trúc, lộ trình, kết quả, paper
```

[Kiến trúc](docs/architecture.md) · [Lộ trình](docs/roadmap.md) · [Kết quả đo](docs/results.md) · [Model](docs/models.md) · [Dữ liệu còn thiếu](docs/data-gaps.md) · [Papers](docs/papers.md) · [JD mục tiêu](docs/job-fit.md) · [Giấy phép](LICENSE)
