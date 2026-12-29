# Chạy và huấn luyện model

| Việc | Ở đâu | Trạng thái |
| --- | --- | --- |
| Hỏi đáp khi phát triển | Ollama trên máy, CPU | Code sẵn, chưa thử với model thật |
| Bản demo công khai | Giao diện và API trên Vercel, LLM qua AI Gateway | PLANNED |
| Fine-tune | GPU trên Modal | PLANNED, lab 7, 8, 10 và 13 |

## Trên máy

Cài [Ollama](https://ollama.com/download), rồi tải model:

```powershell
ollama pull qwen3.5:4b
```

Model nặng khoảng 3,3 GB. Mở backend và đặt câu hỏi, không cần cấu hình gì thêm. Hợp đồng không rời khỏi máy.

`qwen3.5:4b` là mặc định tạm thời, chưa được chọn bằng số đo. [Cách chọn model](models.md)

Ollama có thể chỉ cấp cửa sổ ngữ cảnh 4.096 token khi máy không có GPU lớn. Trong 300 PDF CUAD đã thử, đoạn dài nhất có 6.422 ký tự và
mỗi câu hỏi gửi tối đa 5 đoạn, nên hãy nới cửa sổ rồi mở lại Ollama. API tương thích OpenAI không cho đặt giá trị này theo từng lần gọi.

```powershell
setx OLLAMA_CONTEXT_LENGTH 8192
```

Muốn dùng model khác thì đặt biến trước khi mở backend:

```powershell
$env:CLAUSIA_LLM_MODEL = "tên-model"
```

Trợ lý chat có thể dùng model riêng, nhỏ hơn, để chọn chức năng. Không đặt thì nó dùng chung model ở trên:

```powershell
$env:CLAUSIA_ROUTER_MODEL = "qwen3.5:2b"
```

## Trên Vercel

Vercel Functions không có GPU và chỉ có 2 GB RAM ở gói Hobby, nên không chạy được LLM. Backend trên Vercel gọi model có sẵn qua
[AI Gateway](https://vercel.com/docs/ai-gateway) bằng ba biến môi trường:

| Biến | Giá trị |
| --- | --- |
| `CLAUSIA_LLM_BASE_URL` | `https://ai-gateway.vercel.sh/v1` |
| `CLAUSIA_LLM_MODEL` | Tên model trong danh sách của AI Gateway |
| `CLAUSIA_LLM_API_KEY` | API key của AI Gateway |

Cần xử lý trước khi deploy công khai:

- **Kích thước file:** Vercel nhận request tối đa 4,5 MB ở gói Hobby, còn Clausia cho phép 8 MiB.
- **Chi phí:** API chưa có xác thực hay giới hạn lượt, nên người lạ có thể dùng hết credit. AI Gateway tính tiền theo token.
- **Quyền riêng tư:** trích đoạn hợp đồng được gửi tới Vercel và nhà cung cấp model. Giao diện phải nói rõ điều này.

Model tự fine-tune không có trong AI Gateway. Muốn dùng nó thì chạy trên máy.

## Fine-tune trên Modal

```text
dữ liệu train → GPU trên Modal → adapter LoRA → gộp với model gốc → GGUF 4-bit → Ollama trên máy
```

Encoder nhỏ như NER không cần Ollama; tải checkpoint về và chạy thẳng bằng PyTorch trên CPU.

Modal CLI không tự đọc file `.modal-profile`, nên chọn profile trước mỗi phiên:

```powershell
.\.venv\Scripts\python -m pip install -e ".[modal]"
$env:MODAL_PROFILE = (Get-Content .modal-profile).Trim()
```

L4 24 GB có giá khoảng 0,74 USD mỗi giờ theo [bảng giá Modal](https://modal.com/pricing) ngày 29/12/2026, chưa tính CPU và
RAM. Đặt `timeout` cho hàm train và lưu checkpoint vào Volume để không mất tiến độ. Chỉ gửi dữ liệu train công khai, không gửi hợp
đồng của người dùng.
