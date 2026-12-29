# Kiểm kê dữ liệu hợp đồng

Kiểm tra gần nhất: **17/12/2026**. Năm dataset, **1.522 file, 437.913.093 byte**. Cây thư mục và cách đổi tên so với
bản upstream nằm trong [README](README.md). Lịch sử di chuyển file và checksum các ZIP gốc còn trong lịch sử Git của
file này và trong các cột provenance của [manifest](manifest.csv).

Đã kiểm tra cấu trúc, số lượng, schema, tham chiếu ID, biên span và SHA-256. Chưa có người rà lại độ đúng của nhãn.

## 1. Phù hợp với tính năng tìm điều khoản

Phân loại: **A** hữu ích trực tiếp sau bước chuẩn bị có kiểm chứng; **B** dùng
cho nghiên cứu/đánh giá tác vụ liên quan; **C** bổ sung hoặc chưa xác lập giá
trị; **D** ngoài phạm vi. Không có dataset loại D trong dữ liệu cục bộ đã xét.

| Dataset | Loại | Text / ID | Truy vấn / nhãn liên quan | Span / evidence | PDF / trang |
| --- | --- | --- | --- | --- | --- |
| CUAD | A, có điều kiện | Toàn văn trong JSON, title và file nguồn | Câu hỏi theo 41 loại điều khoản, answer span; chưa phải truy vấn tự do đã rà | Character offset trong context JSON | Có PDF; chưa có mapping span → trang được xác minh |
| ACORD | B | Clause text và `_id` | Có query và qrels điểm 0–4 | Clause ID; không có offset về hợp đồng gốc | Không có PDF, số trang hay nguồn hợp đồng trong schema corpus |
| ContractNLI | B | Toàn văn, ID, `file_name`, URL, loại nguồn | 17 giả thuyết và ba nhãn NLI; chưa phải relevance của tìm kiếm | Character spans và chỉ số evidence | Có nguồn PDF/TXT/HTM, thiếu một PDF đã nêu; chưa có mapping trang |
| MAUD | B | 152 TXT, `contract_name`, đoạn văn trong CSV | 92 câu hỏi, nhãn/câu trả lời cho đọc hiểu | Không có character offset tường minh | Không có PDF hoặc số trang |
| ContractNER | B, nghiên cứu NER | Chunk ID, text, token; ID không duy nhất toàn cục | Nhãn 18 loại thực thể; không có truy vấn/qrels | Token span, không phải character offset | Không có PDF, trang hay ID hợp đồng gốc trong schema |

ACORD đánh giá tìm điều khoản mẫu cho soạn thảo trên một corpus. Sản phẩm hiện
tìm trong **một hợp đồng người dùng tải lên** rồi mở trang gốc. CLI đánh giá
hiện tại không đọc trực tiếp định dạng BEIR của ACORD. Nhãn NLI, nhãn thực thể
hoặc nhãn phân loại cũng không tự chuyển thành benchmark truy xuất và dẫn trang.

## 2. CUAD v1

- **Nguồn:** [The Atticus Project](https://www.atticusprojectai.org/cuad),
  [bản phân phối người dùng đã chọn](https://huggingface.co/datasets/theatticusproject/cuad/tree/main/CUAD_v1).
  Archive tải ban đầu không có trên máy. Không xác nhận byte với một release
  upstream mới; checksum hiện tại xác nhận bảo toàn bản cục bộ có trước task.
- **Ngôn ngữ / loại:** tiếng Anh; hợp đồng thương mại, chủ yếu từ SEC EDGAR.
- **Path:** `data/raw/datasets/cuad/`.
- **File:** 510 PDF hợp đồng, 200 TXT hợp đồng, JSON SQuAD, CSV chính, 28 báo cáo
  XLSX theo nhóm, một README TXT và một datasheet PDF. Tổng đếm theo đuôi gồm
  511 PDF và 201 TXT vì có tài liệu hướng dẫn. README upstream nói có 510 TXT;
  bản cục bộ chỉ có 200, chưa tải thêm hoặc sinh TXT còn thiếu.
- **Annotation:** 510 title, 20.910 QA, 13.823 answer spans, 41 nhóm điều khoản.
  `answer_start` là offset trong context JSON; kiểm tra toàn bộ answer text
  khớp context tại offset, không phát hiện sai lệch. CSV có 510 dòng dữ liệu,
  83 cột. Không ép các điều khoản dài thành câu trả lời scalar khi dùng cho
  truy xuất.
- **Split:** bản cục bộ là JSON gộp; không có file train/dev/test tách riêng.
  Chưa tạo split hoặc ground truth đã kiểm chứng cho Clausia.
- **Mapping:** 506 title khớp chính xác stem PDF. Bốn title dưới đây cần mapping
  tên file; chưa kết luận thiếu tài liệu:

```text
ELECTRAMECCANICA VEHICLES CORP. - Manufacturing Agreement
HarpoonTherapeuticsInc_20200312_10-K_EX-10.18_12051356_EX-10.18_Development Agreement
NETGEAR,INC_04_21_2003-EX-10.16-AMENDMENT TO THE DISTRIBUTOR AGREEMENT BETWEEN INGRAM MICRO AND NETGEAR
Principal Life Insurance Company - Broker Dealer Marketing and Servicing Agreement
```

- **Giấy phép:** phần LICENSE trong
  `documentation/readme.txt` ghi CC BY 4.0, cho dùng
  thương mại/phi thương mại với nghĩa vụ attribution. Upstream không bảo đảm
  giấy phép của từng hợp đồng gốc và dẫn thêm privacy policy/disclaimer;
  quyền tái phân phối từng tài liệu gốc cần kiểm tra theo mục đích sử dụng.
- **Khuyến nghị:** giữ; dùng trước cho tập đánh giá PDF nhỏ sau đối chiếu trang.
  `master_clauses.csv` là bảng chính theo khuyến nghị upstream. 28 XLSX dùng để đối chiếu
  nhãn, chưa xác nhận tương đương hoàn toàn với CSV/JSON. Workbook thay
  thế từng được chuyển sang thư mục review; bản đó không còn trên máy.

## 3. ACORD

- **Tên / nguồn:** Atticus Clause Retrieval Dataset,
  [trang dự án](https://www.atticusprojectai.org/acord). Tài liệu trong ZIP
  không chốt một mã release; dùng tên archive và checksum làm định danh bản
  cục bộ, không tự gán phiên bản.
- **Ngôn ngữ / loại:** tiếng Anh; đoạn điều khoản hợp đồng cho truy xuất tiền
  lệ phục vụ soạn thảo, không phải hợp đồng bảo hiểm chỉ vì tên ACORD.
- **Archive / path:** `ACORD Dataset & ReadMe.zip` →
  `data/raw/datasets/acord/`.
- **Schema:** `documents/corpus.jsonl` có 3.931 dòng `_id,text`;
  `annotations/queries.jsonl` có 114 dòng `_id,text,metadata`;
  `annotations/qrels/*.tsv` ánh xạ query ID
  và clause ID sang score. Điểm **0–4** tương ứng xếp hạng **1–5 sao** của
  chuyên gia, không phải xác suất. Giữ cả bảng biến thể độ dài truy vấn ở
  `annotations/query_variants.tsv`.

| Split upstream | Số query | Dòng qrels |
| --- | ---: | ---: |
| train | 51 | 58.529 |
| valid | 6 | 6.142 |
| test | 57 | 61.988 |

Tổng đếm thực tế **126.659 qrels**; README mô tả “over 126,662”. Ghi nhận lệch
này, không sửa nguồn. Query ID không giao nhau giữa các split; mọi ID trong
qrels tìm được trong query/corpus. Điều này chưa chứng minh các điều khoản
độc lập theo hợp đồng gốc, vì corpus chỉ có clause ID và text.

- **Trang / evidence:** qrels là nhãn liên quan theo clause; không có PDF,
  số trang, character offset hay mapping sang hợp đồng gốc.
- **Giấy phép:** `documentation/readme.docx` ghi CC BY 4.0, cho thương mại/phi thương
  mại với attribution. Không thấy LICENSE riêng hoặc bảo đảm quyền đối với
  từng nguồn hợp đồng; quyền nguồn cần kiểm tra thêm trước khi tái phân phối.
- **Khuyến nghị:** giữ để nghiên cứu ranking; định nghĩa rõ ngưỡng relevance
  trên validation trước khi đánh giá. Không dùng test để chọn ngưỡng/model.

## 4. ContractNLI

- **Nguồn:** [trang dự án](https://stanfordnlp.github.io/contract-nli/),
  [repo](https://github.com/stanfordnlp/contract-nli). ZIP có tên
  `contract-nli.zip`, không có mã release trong tên; checksum nhận diện bản này.
- **Ngôn ngữ / loại:** tiếng Anh; thỏa thuận bảo mật (NDA).
- **Path:** `data/raw/datasets/contract_nli/`.
- **Quy mô:** 607 tài liệu trong JSON, 17 giả thuyết cố định. Nguồn được tham
  chiếu gồm 375 PDF, 119 TXT, 113 HTM; đã lấy 606 file nguồn gồm 374 PDF,
  119 TXT, 113 HTM. PDF của train ID 350 chưa giải nén vì path không an toàn;
  archive nguồn hiện không còn tại path cũ.
- **Schema:** `labels` và `documents`; mỗi document có `id,file_name,url,
  document_type,text,spans,annotation_sets`. `spans` chứa khoảng ký tự trong
  `text`. Annotation gắn với hypothesis ID, gồm `choice` và danh sách chỉ số
  tham chiếu vào `spans`; nhãn là `Entailment`, `Contradiction`, `NotMentioned`.
  Evidence được định nghĩa cho hai nhãn đầu, không phải số trang PDF.

| Split upstream | Tài liệu | PDF tham chiếu | TXT | HTM |
| --- | ---: | ---: | ---: | ---: |
| train | 423 | 261 | 83 | 79 |
| dev | 61 | 38 | 12 | 11 |
| test | 123 | 76 | 24 | 23 |

ID và tên file không giao nhau giữa ba split. Kiểm tra mọi biên span và chỉ số
evidence không phát hiện giá trị ngoài miền. Tuy nhiên, SHA-256 file nguồn phát
hiện **một cặp nội dung trùng ở train/test**, chi tiết ở mục 7. Không coi
split độc lập chỉ vì ID khác nhau. Chưa rà annotation bằng con người hoặc ánh
xạ JSON text sang số trang vật lý của PDF.

- **Giấy phép:** `LICENSE`, `TERMS` và `readme.md` trong `documentation/` ghi
  CC BY 4.0; thương mại được
  phép theo giấy phép với attribution. TERMS có điều khoản về website bên thứ
  ba và khiếu nại bản quyền; không suy ra giấy phép bao phủ mọi quyền nguồn.
- **Khuyến nghị:** giữ cho NLI và nghiên cứu evidence. Nếu chuyển thành câu hỏi
  tìm kiếm cần xác minh ý nghĩa nhãn, evidence và mapping tài liệu/trang riêng.

## 5. MAUD v1

- **Tên / nguồn:** Merger Agreement Understanding Dataset,
  [The Atticus Project](https://www.atticusprojectai.org/maud). README/datasheet
  xác định bản v1; archive giữ nguyên tên
  `MAUD Dataset (Final Publication)-20261216T113823Z-1-001.zip`.
- **Ngôn ngữ / loại:** tiếng Anh; 152 hợp đồng sáp nhập TXT, 92 câu hỏi.
- **Path:** `data/raw/datasets/maud/`.
- **Schema:** ba CSV có 10 cột: `data_type,contract_name,text,answer,label,
  question,subquestion,text_type,id,category`. Tài liệu liệt kê 9 cột nhưng file
  có thêm `id`. Giữ nguyên schema thực tế.
- **Annotation:** `main` dùng đoạn từ hợp đồng; `abridged` là đoạn rút gọn;
  `rare_answers` có chỉnh sửa/tổng hợp để tạo câu trả lời hiếm. Phải phân biệt
  các loại này, không coi toàn bộ là câu chữ nguyên gốc dùng cho evidence.

| Split | Tổng dòng | main | rare_answers | abridged |
| --- | ---: | ---: | ---: | ---: |
| train | 25.827 | 13.256 | 2.924 | 9.647 |
| dev | 6.753 | 3.471 | 756 | 2.526 |
| test | 6.651 | 3.896 | 0 | 2.755 |

Tổng **39.231 dòng**. Cả ba CSV có đủ **152 `contract_name` của loại main**;
giao theo hợp đồng main của mỗi cặp split đều là 152. Giao loại abridged lần
lượt là train/dev 92, train/test 93, dev/test 92. README/datasheet mô tả gom
cùng hợp đồng vào một split để tránh leakage, nhưng file thực tế không đáp ứng
điều đó. Giữ nguyên split upstream trong raw; chưa dùng để báo cáo khả năng
tổng quát hóa sang hợp đồng mới. Xem thêm cặp TXT trùng ở mục 7.

- **Trang / evidence:** TXT và đoạn trong CSV, không có PDF, số trang hoặc
  character offset tường minh để kiểm tra thao tác mở trang gốc.
- **Giấy phép:** `documentation/readme.docx` và `documentation/datasheet.docx` ghi
  CC BY 4.0, cho dùng thương mại/phi thương mại với attribution; upstream không
  bảo đảm quyền của hợp đồng/deal-point text bên dưới. Quyền nguồn vẫn cần rà.
- **Khuyến nghị:** giữ cho nghiên cứu đọc hiểu/phân loại; chưa ưu tiên cho
  benchmark dẫn trang PDF. Mọi bản làm sạch/chia tập sau này nằm ngoài raw.

## 6. ContractNER — đã tải và kiểm tra cấu trúc

- **ID đúng:** [`agilelab-org/ContractNER_Dataset`](https://huggingface.co/datasets/agilelab-org/ContractNER_Dataset).
  Đã tải file gốc ở revision
  `d892bd10ddc9b06de6382e940cb3fec9ad35de17`; `lastModified` 23/06/2026.
  Code ví dụ trong card còn dẫn alias khác; giữ ID người dùng cung cấp.
- **Path / dung lượng:** `data/raw/datasets/contract_ner/`, bốn file gốc tổng
  **5.891.400 byte**, khoảng 5,62 MiB. Không có ZIP; các path tải trực tiếp là
  `README.md`, `labels.json`, `data/train.jsonl`, `data/test.jsonl`. Hiện tại
  README nằm ở `documentation/readme.md`; ba file còn lại trong `annotations/`.
  Không lấy `.gitattributes`
  vì đây là cấu hình lưu trữ upstream, không cần để đọc dataset.
- **Ngôn ngữ / nguồn:** card mô tả các đoạn hợp đồng tiếng Anh từ SEC EDGAR;
  chưa đối chiếu từng đoạn với hợp đồng gốc.
- **Số đếm thực tế:** train **3.241 đoạn / 7.644 entity annotations**, test
  **158 đoạn / 529 annotations**; tổng **3.399 đoạn / 8.173 annotations** và
  18 loại thực thể khớp `labels.json`. Card ghi 3.082 train / 158 test, tổng
  3.240 và mô tả chia 80/20; cả số đếm lẫn tỷ lệ không khớp file thực tế
  (khoảng 95,4/4,6). Giữ nguyên raw và ghi lệch, không sửa dataset card gốc.
- **Schema đã kiểm tra:** mọi dòng JSONL có `id,text,ner,tokenized_text`.
  Entity là `[start_tok,end_tok,label]`, khoảng **token bao gồm hai đầu**;
  toàn bộ 8.173 span trong miền token hợp lệ. Chưa kiểm chứng độ đúng ngữ nghĩa
  của nhãn hoặc căn chỉnh token ↔ text. Không có PDF, trang hay ID hợp đồng
  nguồn trong schema; chưa thể đánh giá dẫn trang trực tiếp.
- **ID / split:** 3.241 ID duy nhất trong train, 157 ID duy nhất trên 158 dòng
  test; 12 giá trị ID xuất hiện ở cả hai split. Không dùng `id` làm khóa toàn
  cục; dữ liệu xử lý sau này cần giữ split và số dòng nguồn. Mỗi split không
  có text byte-identical nội bộ và không có text giống hệt nhau giữa hai split.
  Chưa kiểm tra gần trùng hoặc độc lập theo hợp đồng gốc; không tự chia lại raw.
- **Toàn vẹn:** tải vào thư mục tạm mới, kiểm tra size và Git blob SHA-1 của
  từng file với metadata Hugging Face ở revision trên trước khi chuyển sang
  path cuối. SHA-256 từng file được ghi trong manifest. URL nguồn có dạng
  `https://huggingface.co/datasets/agilelab-org/ContractNER_Dataset/resolve/<revision>/<path-tương-đối-trong-dataset>`.
  Lấy path upstream từ `pre_cleanup_path` trong manifest, bỏ tiền tố
  `data/raw/datasets/contract_ner/`, để tái lập URL sau khi đổi tên cục bộ.
- **Giấy phép:** card khai báo Apache 2.0, cho dùng thương mại theo điều kiện
  giấy phép. Không thấy LICENSE riêng trong cây công bố; quyền của hợp đồng
  nguồn là **Unknown – requires verification**. Chưa xác nhận quyền tái phân
  phối từ việc chỉ đọc card.
- **Khuyến nghị:** giữ cho nghiên cứu NER, chẳng hạn trích các bên, ngày hiệu
  lực và số tiền. Không dùng train/test của chunk như bằng chứng chia tập độc
  lập theo hợp đồng. Chưa train, fine-tune hoặc chạy model trên dữ liệu này.

## 7. File trùng

Đếm SHA-256 trên toàn bộ file giữ lại phát hiện bốn nhóm byte trùng. **Giữ
cả hai file trong mỗi nhóm**, vì annotation tham chiếu các ID/tên nguồn khác
nhau. Không bỏ file chỉ dựa vào dung lượng/hash; bước chuẩn bị đánh giá sau
này phải gom trùng và kiểm tra gần trùng trước khi chia theo hợp đồng.

| Dataset | Hai nguồn có cùng byte | Tình trạng tham chiếu / quyết định |
| --- | --- | --- |
| CUAD | Hai PDF `ADUROBIOTECH,INC_06_02_2020-EX-10.7-CONSULTING AGREEMENT.PDF` và bản có hậu tố `(1)` | Hai title JSON riêng; giữ cả hai. |
| ContractNLI | `714562_0001104659-19-001345_a18-42231_6ex10d8.htm` và `1041550_0001104659-19-001346_a18-42231_6ex10d8.htm` | Train ID 515 và 548; giữ cả hai. |
| ContractNLI | `736291_0000930661-99-001320_document_3.txt` và `86115_0000930661-99-001321_document_3.txt` | **Train ID 391 và test ID 395**; giữ nguồn, đánh dấu leakage theo nội dung. |
| MAUD | `contract_148.txt` và `contract_149.txt` | Hai ID đều có trong các CSV split; giữ cả hai. |

Bốn nhóm trên chỉ gồm file trùng từng byte. `clausia.evaluation.cuad.assign_splits` gom thêm các hợp đồng CUAD gần trùng
theo nội dung trước khi chia tập. Bốn dataset còn lại chưa kiểm tra gần trùng.

## 8. Manifest

[`manifest.csv`](manifest.csv) có một dòng cho mỗi file dữ liệu, không gồm các file hướng dẫn.

| Cột | Ý nghĩa |
| --- | --- |
| `dataset` | `cuad`, `acord`, `contract_nli`, `maud`, `contract_ner` |
| `kind` | Loại archive hoặc file dataset được giữ lại |
| `path` | Đường dẫn tương đối từ gốc repo |
| `format`, `size_bytes`, `sha256` | Định dạng, số byte và SHA-256 của file hiện tại |
| `source_archive`, `archive_member` | Path ZIP dùng khi giải nén và member gốc (provenance lịch sử, ZIP không còn tại path cũ); trống với nguồn tải trực tiếp |
| `previous_path` | Path lịch sử trước lần audit đầu đối với file có sẵn; trống với file mới giải nén hoặc tải trực tiếp |
| `pre_cleanup_path` | Path ngay trước lần chuẩn hóa bên trong dataset ngày 17/12/2026; ánh xạ một-một sang `path` hiện tại, kể cả hai file giữ nguyên vị trí |
