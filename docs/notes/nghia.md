# Ghi chép của Nghĩa

Viết để Trang đọc và học theo. Bài mới nhất nằm trên cùng. Không chép nội dung hợp đồng thật.
[Ghi chép của Trang](trang.md) · [Chia task](../tasks.md) · [Kết quả đo](../results.md)

<!-- Chép mẫu này cho mỗi việc:

## Ngày — Tên việc (link PR)

- **Đã làm:** kết quả, và vì sao chọn cách này.
- **Vướng ở đâu:** triệu chứng và nguyên nhân thật.
- **Sửa thế nào:** kể cả cách đã thử mà không được.
- **Học được gì:** điều sẽ làm khác lần sau.
- **Nên đọc:** file code, paper hoặc tài liệu liên quan.
-->

## 30/12/2026 — Giao diện rà soát, so sánh và trợ lý

- **Đã làm:** bốn tab Điều khoản, Rà soát, So sánh, Trợ lý. Cả bốn dùng chung `useDesk()` để tô một đoạn trong khung đọc, nên không phải sửa
  `features/viewer` của Trang. "Hỏi AI" nhập vào Trợ lý, vì chat làm được mọi việc của nó và vẫn chạy khi LLM tắt.
- **Vướng ở đâu:**
  - Mở Rà soát với hợp đồng mẫu thì mục Số tiền trống, dù hợp đồng ghi "SGD 4,500". Mọi test đều xanh: danh sách tiền tệ thiếu SGD, và người
    viết test cũng không nghĩ tới nó.
  - Phím `/` đổi tab nhưng không đưa con trỏ vào ô nhập.
  - Chạy lint, test và build cùng lúc, màn hình không báo test hỏng. Thực ra test **chưa hề chạy**, vì thư mục ghi log chưa kịp được tạo.
- **Sửa thế nào:**
  - Viết test đỏ cho SGD, JPY, S$ rồi mới sửa mẫu câu chữ.
  - Phần tử đang ẩn không nhận được con trỏ. Chờ bằng `requestAnimationFrame` không ăn, chưa rõ vì sao; bắt React vẽ xong bằng `flushSync` rồi gọi
    `focus()` thì được.
  - Chạy lại test và đọc mã thoát (0 là qua) cùng số test đã chạy.
- **Học được gì:**
  - Tự bấm thử với tài liệu không phải do mình viết ra để làm test.
  - Dùng **LLM giả** để đi hết các nhánh: một server vài chục dòng, trả lời theo kịch bản, gồm cả trích dẫn bịa và trả lời thật chậm để bấm
    Dừng. Trỏ backend sang nó bằng `CLAUSIA_LLM_BASE_URL`. Cách này chỉ chứng minh giao diện xử lý đúng, không nói gì về chất lượng model.
  - "Không thấy" khác "không có". Còn trang scan chưa đọc được thì màn hình nào cũng phải nói ra. Khi OCR của Trang chạy, backend chỉ cần bỏ trang đó
    khỏi `pages_without_text`.
- **Nên đọc:** `frontend/src/components/desk.ts`, `frontend/src/features/chat/useChat.ts`, `frontend/src/utils/diff.ts`.

## 30/12/2026 — Lab 2: chia đoạn theo điều khoản

- **Đã làm:** `split_clauses` cắt tại tiêu đề như `12. Termination`, `Section 4`, `Điều 5.`; so 16 cấu hình. **Giữ cách cũ**, vì chưa cấu hình nào hơn
  một cách chắc chắn. [Bảng đầy đủ](../results.md#cách-chia-đoạn-trên-cuad-validation-30122026)
- **Vướng ở đâu:** chia theo điều khoản, tối đa 150 từ, đưa Hit@5 từ 0,490 lên 0,564. Trông như thắng lớn. Nhưng năm đoạn của nó có trung bình 363 từ, cách
  cũ chỉ 215 từ: nó trúng nhiều hơn vì được đưa ra nhiều chữ hơn.
- **Sửa thế nào:** cho mọi cấu hình đúng 500 từ rồi so lại. Phần hơn còn +0,013, khoảng tin cậy từ −0,002 tới +0,029, tức là chưa kết luận được.
- **Học được gì:**
  - Trước khi so, hỏi "hai bên có cùng ngân sách không?". Ngân sách có thể là số từ, số giây, số tiền, hoặc độ phân giải ảnh khi so hai engine OCR.
  - Thử 15 cấu hình thì cái đứng đầu thường gặp may. Ghi rõ đã thử bao nhiêu cái.
  - Kết quả "không hơn" vẫn đáng ghi, để người kia khỏi làm lại.
- **Nên đọc:** `src/clausia/evaluation/chunking.py`, nhất là lớp `WordBudget`.

<details>
<summary>Trả lời câu hỏi phỏng vấn của lab 2 (tự trả lời trước khi mở)</summary>

- **Overlap giải quyết gì, tốn gì?** Câu trả lời nằm ngay chỗ cắt vẫn trọn trong một đoạn. Đổi lại phải lưu và tìm trên nhiều đoạn hơn, và top-k chứa
  chữ trùng nhau. Với cửa sổ 100 từ, chồng 50% làm span recall ở cùng 500 từ **giảm** 0,017 so với chồng 20%.
- **Vì sao so ở cùng k không công bằng?** Đoạn dài đưa ra nhiều chữ hơn, nên dễ chạm đáp án hơn và tốn nhiều token hơn.
- **Điều khoản vắt qua hai trang?** Chia thành hai đoạn, mỗi đoạn giữ số trang và offset của trang nó. Cái giá là mỗi đoạn chỉ có một phần điều khoản.
</details>

## 30/12/2026 — Lab 1: BM25 chắc tới đâu và trượt vì sao

- **Đã làm:** khoảng tin cậy 95% cho Hit@5 là 0,461–0,518 quanh 0,490, và nhãn nguyên nhân cho 20 câu trượt.
  [Số đo](../results.md#bm25-trượt-vì-sao-30122026)
- **Vướng ở đâu:** *Parties* và *Document Name* kéo điểm xuống nhiều nhất, nhưng chúng không phải điều khoản: đáp án là tên công ty và tiêu đề. Bỏ ra
  thì Hit@5 là 0,565.
- **Sửa thế nào:** báo cả hai số và nói rõ đã bỏ gì, thay vì chọn số đẹp hơn.
- **Học được gì:**
  - **Lấy mẫu lại theo hợp đồng.** Mỗi hợp đồng có khoảng 13 truy vấn cùng dễ hoặc cùng khó. Coi chúng độc lập thì khoảng tin cậy hẹp giả tạo.
    Lab 5 cũng vậy: các dòng trong một trang scan phụ thuộc nhau, nên lấy mẫu lại theo trang hoặc theo tài liệu, bằng chính hàm `bootstrap_ci`.
  - **So hai cách thì lấy hiệu trên từng truy vấn**, rồi tính khoảng tin cậy của hiệu. Độ khó riêng của mỗi câu bị trừ đi, nên thấy được khác biệt nhỏ hơn.
  - **Đọc lỗi trước khi chọn việc tiếp theo.** 495/793 câu trượt (62%) không có đoạn đúng nào chứa dù chỉ một từ của truy vấn: hợp đồng viết "right of
    first refusal", truy vấn là "Rofr". Nhờ vậy đoán trước được là lab 2 giúp ít, và embedding ở lab 3 đáng làm hơn.
- **Nên đọc:** `src/clausia/evaluation/ranking.py`; [BM25 and Beyond](https://doi.org/10.1561/1500000019).

```powershell
.\.venv\Scripts\python -m clausia.evaluation.ranking runs/moi.jsonl --baseline runs/cu.jsonl
.\.venv\Scripts\python -m clausia.evaluation.misses --count 20 --seed 0
```

<details>
<summary>Trả lời câu hỏi phỏng vấn của lab 1 (tự trả lời trước khi mở)</summary>

- **MRR và nDCG khác nhau thế nào?** MRR chỉ nhìn đoạn đúng đầu tiên; nDCG tính mọi đoạn đúng và nhận cả điểm nhiều mức. MRR gây hiểu nhầm khi cần đủ các
  đoạn: điều khoản nằm ở ba chỗ mà chỉ tìm ra một chỗ ở hạng 1 thì MRR vẫn là 1.
- **Vì sao lấy mẫu lại theo truy vấn cho khoảng quá hẹp?** Số bằng chứng độc lập gần với 116 hợp đồng hơn là 1.556 truy vấn.
- **Hit@5 từ 0,49 lên 0,51, có phải nhiễu không?** Bootstrap hiệu trên từng truy vấn theo hợp đồng, xem khoảng có chứa 0 không. Rồi hỏi thêm: đã thử bao nhiêu cấu
  hình, hai bên có cùng ngân sách không?
</details>

## 30/12/2026 — Kiểm tra file riêng tư trên Git

- **Đã làm:** rà cả repo và lịch sử. Không file nào bị ignore mà còn trên Git; `.env`, `GUIDE.md` và dataset chưa từng được đưa lên.
- **Học được gì:** `.gitignore` không có tác dụng với file Git đã theo dõi từ trước. Repo này công khai, nên khóa API đã lên thì phải thu hồi ngay.

```powershell
git ls-files -ci --exclude-standard       # file bị ignore mà vẫn trên Git; rỗng là tốt
git log --all --oneline -- .env GUIDE.md  # file từng nằm trong lịch sử; rỗng là tốt
git rm --cached ten-file                  # gỡ khỏi Git, giữ bản trên máy; lịch sử vẫn còn
```
