# Kiến trúc Clausia

```mermaid
flowchart LR
  UI[React] -->|file + truy vấn| API[FastAPI]
  API --> R[ingest: đọc trang, chia đoạn]
  R --> S[retrieval: xếp hạng]
  S -->|/contracts/search| UI
  S -->|/contracts/ask| G[generation: prompt, kiểm tra trích dẫn]
  G <-->|API tương thích OpenAI| M[Ollama trên máy]
  G --> UI
  UI -->|/contracts/chat| C[assistant: chọn chức năng]
  C --> S
  C --> G
  C --> V[review: danh sách, số liệu, so sánh]
  E[evaluation] --> R
  E --> S
```

| Module | Việc phụ trách | Được import |
| --- | --- | --- |
| `types` | Kiểu dữ liệu dùng chung | Không import module nào của clausia |
| `ingest` | PDF/TXT thành trang, trang thành đoạn có offset | `types` |
| `retrieval` | Xếp hạng đoạn, theo giao diện `Retriever` | `types`, `ingest.chunking` |
| `generation` | Gọi LLM, kiểm tra trích dẫn | `types`, `config`, `retrieval.base` |
| `review` | Rà soát bằng luật: mục nên đọc kỹ, ngày và số tiền, so hai phiên bản | `types` |
| `assistant` | Chọn chức năng cho tin nhắn rồi chạy | `types`, `retrieval.base`, `generation`, `review` |
| `evaluation` | Đo trên dữ liệu có nhãn | Tất cả, trừ `api` |
| `api` | Ghép các bước thành HTTP; `deps` đọc tệp, mỗi nhóm route một file | Tất cả, trừ `evaluation` |

Các module dưới đây **chưa có**. Chúng được tạo khi có code chạy được, theo đúng luật import này.

| Module | Việc phụ trách | Được import |
| --- | --- | --- |
| `vision` | Xử lý ảnh, OCR, bố cục, bảng, chữ ký, con dấu; trả `SourcePage` | `types` |
| `storage` | Tài khoản, hồ sơ, phiên bản, tệp gốc | `types`, `config` |
| `jobs` | Nhận việc chạy lâu và chạy ở nền | Tất cả, trừ `api` và `evaluation` |
| `training` | Chuẩn bị dữ liệu và fine-tune | Tất cả, trừ `api` |

Mỗi module có một người phụ trách, ghi trong [chia task](tasks.md).

Bộ đánh giá gọi đúng class mà API dùng, nên số đo phản ánh sản phẩm.

## Đọc và chia đoạn

Văn bản được đưa về Unicode NFC khi đọc, vì một số PDF tách dấu tiếng Việt thành ký tự riêng. Mọi offset tính trên văn bản NFC.
Từ khóa và tin nhắn cũng được đưa về NFC trước khi so.

`ingest.reader` nhận tối đa 8 MiB, 200 trang PDF hoặc một triệu ký tự. PDF giữ số trang vật lý từ 1; TXT có
`page_number = null`. Trang không có lớp chữ được liệt kê trong `pages_without_text`. Nếu cả file không có chữ,
API trả 422.

PDF chỉ khóa quyền in hoặc sửa vẫn đọc được. Nếu PDF đó mã hóa AES thì máy phải có gói `cryptography`; thiếu gói này, API báo cần
mở khóa. Mọi lỗi của pypdf khi đọc tệp hỏng đều thành 422.

`ingest.chunking` tách theo dòng trống, rồi cắt đoạn dài bằng cửa sổ 100 từ, bước 80 từ. Mọi đoạn giữ cặp offset
`[start, end)` theo ký tự Unicode trong trang nguồn. Đoạn không vượt qua ranh giới trang.

`ingest.clauses` cắt tại tiêu đề điều khoản, gồm cả `Điều 5.` và `ĐIỀU 5`. API **chưa dùng** nó, vì chưa hơn cách đang dùng khi gửi cùng số từ.
[Số đo](results.md#cách-chia-đoạn-trên-cuad-validation-30122026)

### Khối trên trang

PLANNED, thêm vào `types` khi làm lab 6. `SourcePage` sẽ có thêm `blocks`; tìm kiếm, hỏi đáp và rà soát vẫn chỉ đọc `text` cùng offset, nên
không phải chờ phần đọc ảnh.

```python
class Block(BaseModel):
    kind: Literal["title", "text", "table", "signature", "stamp"]
    start: int  # offset trong SourcePage.text
    end: int
    box: tuple[float, float, float, float]  # trái, trên, phải, dưới; tỷ lệ 0–1 theo trang
    confidence: float | None = None  # chỉ khi engine cung cấp
```

## Tìm kiếm

`BM25Index` tính độ hiếm của từ trong phạm vi một hợp đồng và chỉ trả đoạn có điểm dương. Khi bằng điểm, đoạn đứng
trước xếp trước. Hai cách đặt dấu như "toà" và "tòa" được tính là một từ. BM25 bỏ sót điều khoản diễn đạt bằng từ khác và không tìm được bằng ngôn ngữ khác với hợp đồng.

## Hỏi đáp

1. Lấy 5 đoạn từ `Retriever`. Không có đoạn nào thì trả `not_found`, không gọi LLM.
2. Gửi các đoạn đánh số và câu hỏi dưới dạng JSON. LLM phải trả JSON theo schema gồm câu trả lời và trích dẫn.
3. Tìm từng trích dẫn trong đoạn nguồn, chỉ bỏ qua khác biệt khoảng trắng. Trích dẫn không khớp bị loại.
4. Không còn trích dẫn nào thì trả `unverified` và giữ lại câu trả lời.

Trích dẫn khớp chứng minh câu chữ có trong hợp đồng. Nó **chưa** chứng minh câu trả lời suy ra đúng từ câu chữ đó;
phép đo này thuộc lab 9.

| Lỗi | HTTP |
| --- | --- |
| Chưa mở Ollama hoặc chưa tải model | 503 |
| LLM quá thời gian | 504 |
| LLM lỗi hoặc trả sai định dạng | 502 |

Mọi lỗi có dạng `{"detail": "câu tiếng Việt"}`. Lỗi 422 không lặp lại đầu vào, vì đầu vào có thể là câu chữ của hợp đồng.

## Rà soát không cần LLM

`review.checklist` dò 14 mục bằng mẫu câu chữ Anh–Việt, `review.terms` gom ngày, số tiền, tỷ lệ và thời hạn, `review.compare` so hai
phiên bản theo từng câu và ghép câu cũ với bản sửa giống nó nhất. Kết quả luôn là câu chữ có vị trí trong hợp đồng. Thấy một mục không có nghĩa là điều khoản có lợi; không thấy
không có nghĩa là hợp đồng thiếu nó. Câu vắt qua hai trang bị tách đôi, nên bản PDF dàn trang lại có thể tạo thêm khác biệt.

Trang không có lớp chữ không được so. `/contracts/compare` và `/contracts/chat` liệt kê chúng trong `pages_without_text` và
`previous_pages_without_text`, nên `changes` rỗng chưa chắc là hai bản giống nhau.

## Trợ lý chat

1. Bộ chọn nhận tin nhắn, tối đa 6 lượt trước và ngôn ngữ hợp đồng. Nó trả JSON gồm một trong 7 chức năng và từ khóa theo ngôn ngữ của
   hợp đồng, nên hỏi tiếng Việt vẫn tìm được trên hợp đồng tiếng Anh.
2. Code chạy đúng một chức năng. Model không tự viết kết quả; chỉ câu trả lời của `ask` là do LLM viết, kèm trích dẫn đã đối chiếu.
3. Model tắt hoặc trả sai định dạng thì bộ chọn chuyển sang luật, và `routed_by` ghi `rules`. Nếu LLM trả lời cũng tắt, `ask` trả các đoạn
   liên quan thay cho câu trả lời.

Bộ chọn **không nhận nội dung hợp đồng**, nên câu lệnh cài trong hợp đồng không đổi được chức năng sẽ chạy. Server không lưu hội thoại;
giao diện gửi lại lịch sử ở mỗi lượt.

Giao diện nhập "Hỏi AI" vào tab Trợ lý. Câu gợi ý luôn gửi bằng tiếng Việt, vì bộ chọn đã đổi từ khóa sang ngôn ngữ của hợp đồng.

## Khung đọc hợp đồng

Bốn tab Điều khoản, Rà soát, So sánh và Trợ lý cùng điều khiển khung đọc qua `useDesk()` trong `frontend/src/components/desk.ts`: tô một đoạn, đi tới đoạn
trước hoặc sau, mở một trang, lưu vào phiếu. Tab ẩn vẫn được giữ trong trang, nên đổi tab không mất kết quả.

Giao diện vẽ PDF bằng pdf.js trong trình duyệt, còn đoạn trích đến từ pypdf ở backend. Hai thư viện khác nhau ở khoảng
trắng và cách ghép ký tự, nên `frontend/src/utils/locate.ts` chỉ so chữ và số để tìm lại đoạn trên trang. Không đủ chắc
thì giao diện mở đúng trang và báo không tô được. Với TXT, giao diện dùng thẳng offset của backend.

Bản đồ điều khoản là 9 lượt `POST /contracts/search` chạy lần lượt ngay khi mở hợp đồng. Mỗi vạch là một trong 5 đoạn
khớp từ khóa nhất, đặt theo số trang với PDF và theo offset với TXT. Không có vạch chỉ có nghĩa là không thấy từ khóa. Phiếu
trích dẫn nằm trong bộ nhớ của trang và mất khi đổi tệp hoặc tải lại.

## Dữ liệu và bảo mật

- Không ghi hợp đồng ra đĩa. Bốn hợp đồng gần nhất nằm trong bộ nhớ tiến trình để khỏi đọc lại ở câu hỏi sau.
- Chế độ hỏi đáp gửi tối đa 5 đoạn cùng câu hỏi tới LLM. Mặc định LLM chạy trên máy nên không gì rời khỏi máy. Tìm kiếm không gửi gì ra ngoài.
- Nội dung hợp đồng là dữ liệu không tin cậy. Prompt đặt nó trong chuỗi JSON, còn code chỉ chấp nhận trích dẫn khớp
  nguồn. Hai lớp này giảm rủi ro prompt injection, không loại bỏ hoàn toàn.
- API chưa có xác thực, nên chỉ chạy ở `127.0.0.1`.

## Quyết định

**30/12/2026: giao diện dùng `/contracts/chat` cho mọi câu hỏi, thay cho `/contracts/ask`.** Một ô nhập làm được cả bảy chức năng và vẫn trả đoạn liên quan khi
LLM tắt. Đổi lại, mỗi câu hỏi thêm một lần gọi model để chọn chức năng. Route `/contracts/ask` được giữ cho ai gọi API trực tiếp.

**30/12/2026: tách `api.py` thành package theo nhóm route.** Hai người làm song song mà không sửa cùng một file. Lệnh chạy
`clausia.api:app` và mọi URL giữ nguyên. Giao diện cũng chia theo chức năng trong `frontend/src/features/`.

**30/12/2026: OCR nằm trong `vision`, thay cho `ingest`.** OCR kéo theo OpenCV và PaddleOCR. Tách riêng thì người chỉ làm NLP không phải cài
chúng. `api` chọn đường đọc cho từng trang: có lớp chữ thì dùng `ingest`, trang trống thì dùng `vision`.

**30/12/2026: dùng PostgreSQL cho dữ liệu, tìm vector và hàng đợi. PLANNED, mốc M2.** Khách chỉ phải vận hành và sao lưu một dịch vụ. Tìm
vector dùng pgvector; job nằm trong một bảng. Tệp gốc nằm trên ổ đĩa của khách. Thêm Redis hay vector database riêng chỉ khi số đo tải cho
thấy PostgreSQL không đủ. Từ mốc này hợp đồng được ghi ra đĩa, nên phải có tài khoản, phân quyền và xóa theo hạn đi cùng.

**30/12/2026: bản cho khách chạy bằng Docker, web công khai chỉ dùng hợp đồng mẫu. PLANNED, mốc M6.** Hợp đồng ở lại máy khách. Vercel không
hợp để chạy OCR hay LLM, nên bản demo dùng kết quả đọc trang đã xử lý sẵn. [Sản phẩm](product.md)

**29/12/2026: vẽ PDF bằng pdf.js thay vì mở tab mới.** Người dùng cần thấy đoạn trích ngay trên bản gốc. Thư viện chỉ
tải khi mở PDF. Font nằm trong bản build nên trình duyệt không gọi máy chủ bên ngoài.

**29/12/2026: bỏ `/parse/classic`, `/parse/vlm` và schema hóa đơn.** Hai route luôn trả 501, giao diện không gọi tới,
và schema có `confidence` mặc định 1.0 dù không engine nào cung cấp. OCR sẽ nằm trong `ingest` và trả về `SourcePage`,
nên các bước sau không cần đổi.

**29/12/2026: chia module theo chức năng thay cho Track A/B.** OCR và VLM là hai cách làm cùng một bước, nên so sánh
được trong cùng bộ đánh giá thay vì tách thành hai hệ thống.

**29/12/2026: trợ lý chọn một chức năng mỗi lượt, chưa phải agent nhiều bước.** Một lần gọi model nhanh hơn trên CPU, dễ đo và dễ
fine-tune. Agent nhiều bước để lại cho lab 12, khi có tập đánh giá để so.

**29/12/2026: chạy LLM trên máy, chỉ dùng Modal để fine-tune.** Hợp đồng ở lại máy và không tốn tiền khi hỏi. Đổi lại, model
phải nhỏ và trả lời chậm hơn GPU. API tương thích OpenAI cho phép bản trên Vercel đổi sang AI Gateway bằng biến môi trường.
[Cách chạy và huấn luyện model](running-llm.md)
