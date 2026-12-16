# Kiểm kê dữ liệu hợp đồng

Ngày kiểm tra gần nhất: **17/12/2026**. Phạm vi: dữ liệu cục bộ, annotation và
tài liệu đi kèm; giữ metadata ba ZIP từ lần audit trước. ContractNER đã tải ở
revision cố định. Cấu trúc trong mỗi dataset đã được chuẩn hóa theo chức năng.

**Đã kiểm tra:** cấu trúc, số lượng, schema, tham chiếu ID, điều kiện hợp lệ
của span, split, SHA-256 và quy tắc Git ignore. Đây chưa phải xác minh ground
truth bằng con người hay đánh giá chất lượng BM25/model. Không tạo split mới,
sửa nội dung file nguồn, train hoặc chạy inference.

## 0. Cấu trúc hiện tại — 17/12/2026

Mỗi dataset dùng `documents/`, `annotations/`, `documentation/` khi có dữ
liệu tương ứng. [README](README.md) ghi cây thư mục đầy đủ. Thay đổi lần này:

| Dataset | Sắp xếp bên trong |
| --- | --- |
| ACORD | Corpus vào `documents/`; query, biến thể query và `qrels/` vào `annotations/`; README vào `documentation/readme.docx`. |
| ContractNER | JSONL và `labels.json` vào `annotations/`; card vào `documentation/readme.md`. |
| ContractNLI | Nguồn vào `documents/pdf/`, `text/`, `html/`; JSON split vào `annotations/`; README, LICENSE và TERMS vào `documentation/`. |
| CUAD | 510 PDF và 200 TXT đặt trực tiếp trong `documents/pdf/`, `documents/text/`; bỏ các lớp Part/loại hợp đồng. Giữ CSV/JSON trong `annotations/`, 28 XLSX trong `category_reports/` với tên snake_case; rút gọn tài liệu hướng dẫn thành `documentation/readme.txt`, `datasheet.pdf`. |
| MAUD | 152 TXT vào `documents/text/`; ba CSV vào `annotations/`; README/datasheet vào `documentation/` với tên ngắn. |

`valid.tsv` (ACORD), `dev.json` (ContractNLI) và `MAUD_dev.csv` (MAUD) được đổi
tên thành `validation.*`. Hai CSV còn lại của MAUD đổi thành `train.csv` và
`test.csv`. Giữ nguyên từng dòng, ID và thành viên split upstream; không suy
ra rằng split đã độc lập theo hợp đồng từ việc đổi tên này.

**Kết quả:** di chuyển/đổi tên 1.520 file; hai annotation tổng của CUAD giữ
path. Gỡ 72 thư mục cũ đã rỗng; không xóa file nguồn. Giữ đủ **1.522 file,
437.913.093 byte**, SHA-256 khớp toàn bộ trước/sau. Manifest thêm
`pre_cleanup_path` cho mapping path trước/sau; các cột provenance cũ giữ nguyên.

Không phát hiện cache, file tải dở hay bản sao dư có thể xóa an toàn. Bốn
nhóm hash trùng vẫn giữ vì có ID/annotation riêng. 28 XLSX CUAD là báo cáo
nhãn theo nhóm, chưa chứng minh tương đương hoàn toàn với CSV/JSON nên giữ
để đối chiếu. Giấy phép, README và datasheet được gom lại thay vì xóa.

Tên file hợp đồng được giữ nguyên. Với ContractNLI, `file_name` vẫn là tên
nguồn upstream; lấy basename và tra trong nhóm định dạng của `documents/`.
Các loader dùng cây thư mục upstream cần nhận path cục bộ mới. Repo hiện chưa
có loader đọc trực tiếp năm dataset này; luồng upload và fixture dùng path
đầu vào riêng.

## 1. Lịch sử lần sắp xếp đầu — 16/12/2026

Trước task, `data/raw/` có ba ZIP ở ngay thư mục gốc, README và
`contracts/CUAD_v1/` gồm 743 file, tổng 159.145.956 byte. `data/processed/`
có `.gitkeep` từ trước, được giữ nguyên. Không có bản giải nén ACORD,
ContractNLI hoặc MAUD ở vị trí khác trong `data/`.

| Nguồn | Vị trí trước | Vị trí sau audit ban đầu (lịch sử) |
| --- | --- | --- |
| Ba ZIP gốc | `data/raw/<tên archive>.zip` | `data/raw/archives/<tên archive>.zip` |
| CUAD | `data/raw/contracts/CUAD_v1/` | `data/raw/datasets/cuad/` |
| Workbook CUAD thay thế | `data/raw/contracts/CUAD_v1/annotations/master_clauses.xlsx` | `data/_review_delete/cuad/master_clauses.xlsx` |
| ACORD, ContractNLI, MAUD | Chỉ có trong ZIP | Giải nén có chọn lọc vào `data/raw/datasets/` |

Tên archive và tên file gốc được giữ nguyên. Với ba ZIP, bỏ lớp thư mục bọc
ngoài của gói khi giải nén; `archive_member` trong manifest giữ đường dẫn
nguyên bản. Bố cục bên trong CUAD được bảo toàn khi chuyển thư mục. Không xóa
vĩnh viễn file người dùng; chỉ bỏ thư mục `data/raw/contracts/` đã rỗng.

| Dataset | File giữ trong `datasets/` | Byte giữ trong `datasets/` | ZIP đã kiểm kê trước (byte) | Khuyến nghị |
| --- | ---: | ---: | ---: | --- |
| CUAD v1 | 742 | 158.120.027 | Không có trên máy | Giữ CSV chính và các file nguồn; xem lịch sử workbook ở mục 9. |
| ACORD | 7 | 12.771.402 | 3.131.196 | Giữ corpus, truy vấn, qrels và tài liệu; XLSX tùy chọn chưa giải nén. |
| ContractNLI | 612 | 83.594.082 | 65.362.913 | Giữ; thiếu một PDF nguồn có path không an toàn chưa được giải nén. |
| MAUD v1 | 157 | 177.536.182 | 29.270.038 | Giữ; datasheet thay thế chưa giải nén. |
| ContractNER | 4 | 5.891.400 | Tải trực tiếp file, không có ZIP | Giữ nguyên JSONL, labels và README ở revision đã ghi. |

Tổng raw payload hiện tại: **1.522 file, 437.913.093 byte**, không tính
README/kiểm kê/manifest. Ba ZIP tại `data/raw/archives/` và thư mục
`_review_delete/` không còn tại các path đã ghi khi bổ sung ContractNER.
Phiên tải này không xóa hoặc khôi phục chúng; metadata archive và ghi chép
chuyển workbook được giữ như lịch sử. Cây hiện tại nằm trong [README](README.md).

## 2. Archive và tính toàn vẹn — lịch sử audit trước

Các số đếm, checksum và kiểm tra ZIP trong mục này là kết quả lần audit ban
đầu. Hiện không còn ba archive tại `data/raw/archives/`; không khẳng định còn
bản dự phòng ở nơi khác. Các file đã giải nén vẫn được kiểm tra bằng manifest.

| Archive trong `data/raw/archives/` | Byte nén | Byte giải nén toàn bộ | File trong ZIP | File đã lấy |
| --- | ---: | ---: | ---: | ---: |
| `ACORD Dataset & ReadMe.zip` | 3.131.196 | 14.302.476 | 8 | 7 |
| `contract-nli.zip` | 65.362.913 | 83.759.009 | 613 | 612 |
| `MAUD Dataset (Final Publication)-20261216T113823Z-1-001.zip` | 29.270.038 | 177.560.820 | 158 | 157 |

SHA-256 archive trước và sau di chuyển ở lần audit ban đầu khớp nhau:

```text
ACORD:       c9e851456a14aed161033b856e9f40f3cc9f46cf7282c2007b143420e93a65c3
ContractNLI: e03fc77bbf8b53e2976a250e81d8a294bc3d5e5fb014521e477dee9340d6287b
MAUD:        ee780678fb0ab63d7a1c04379e603284f23c3aefebbdab619894a212e869ba5e
```

Không phát hiện archive lồng nhau, checkpoint, cache hoặc dataset ngoài domain
trong ba ZIP. Member được kiểm tra path traversal, thành phần path không hợp
lệ trên Windows và symbolic link. Các file được chọn được ghi vào thư mục
tạm mới, không ghi đè file có sẵn; kiểm tra CRC/SHA-256 với ZIP trước khi chuyển
sang thư mục cuối. Toàn bộ byte của CUAD có từ trước cũng được đối chiếu với
snapshot trước di chuyển, kể cả workbook ở `_review_delete/`.

Ba member **chưa giải nén** ở lần audit ban đầu, hiện không có bản file riêng
trong raw; archive chứa chúng cũng không còn tại path cũ:

| Dataset | Archive member | Byte | Lý do |
| --- | --- | ---: | --- |
| ACORD | `ACORD Dataset & ReadMe (external)/supplemental materials/ACORD 2-5 Star Clause Pairs.xlsx` | 1.531.074 | Workbook biểu diễn điểm thay thế, không cần cho corpus/query/qrels hiện tại; không khẳng định giống hệt TSV. |
| ContractNLI | `contract-nli/raw/T:/proc_notices/notices_020_k/notice_doc_18628_158011843.pdf` | 164.927 | Thành phần `T:` không an toàn trên Windows. Train ID 350 tham chiếu `T:\proc_notices\notices_020_k\notice_doc_18628_158011843.pdf`; giữ text/nhãn trong JSON, chưa tạo bản đổi tên hay tự sửa tham chiếu. |
| MAUD | `MAUD Dataset (Final Publication)/SHW copy Datasheet for MAUD v1, anonymized.docx` | 24.638 | Datasheet thay thế; đã giữ README và datasheet chính. |

SHA-256 của ba member trên lần lượt là:

```text
ACORD XLSX: 0cca17a3ed4d5e81aa9a12913754b8ac013022c82e78e229ec9de2f8c7d22866
NLI PDF:    f9b2b9b0366b3ecb250ece1754af1e3b857395b65d8fc7421c65862b0c658298
MAUD DOCX:  2618ac989991f7e4803736bef5645a1b74ad7f8ddf1755a8056250ca9f6dc716
```

## 3. Phù hợp với tính năng tìm điều khoản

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

## 4. CUAD v1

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
  Chưa tạo split hoặc ground truth đã kiểm chứng cho DocAI.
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
  `master_clauses.csv` là bảng chính theo khuyến nghị upstream. Workbook thay
  thế từng được chuyển sang thư mục review; xem lịch sử ở mục 9.

## 5. ACORD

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

## 6. ContractNLI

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
hiện **một cặp nội dung trùng ở train/test**, chi tiết ở mục 9. Không coi
split độc lập chỉ vì ID khác nhau. Chưa rà annotation bằng con người hoặc ánh
xạ JSON text sang số trang vật lý của PDF.

- **Giấy phép:** `LICENSE`, `TERMS` và `readme.md` trong `documentation/` ghi
  CC BY 4.0; thương mại được
  phép theo giấy phép với attribution. TERMS có điều khoản về website bên thứ
  ba và khiếu nại bản quyền; không suy ra giấy phép bao phủ mọi quyền nguồn.
- **Khuyến nghị:** giữ cho NLI và nghiên cứu evidence. Nếu chuyển thành câu hỏi
  tìm kiếm cần xác minh ý nghĩa nhãn, evidence và mapping tài liệu/trang riêng.

## 7. MAUD v1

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
tổng quát hóa sang hợp đồng mới. Xem thêm cặp TXT trùng ở mục 9.

- **Trang / evidence:** TXT và đoạn trong CSV, không có PDF, số trang hoặc
  character offset tường minh để kiểm tra thao tác mở trang gốc.
- **Giấy phép:** `documentation/readme.docx` và `documentation/datasheet.docx` ghi
  CC BY 4.0, cho dùng thương mại/phi thương mại với attribution; upstream không
  bảo đảm quyền của hợp đồng/deal-point text bên dưới. Quyền nguồn vẫn cần rà.
- **Khuyến nghị:** giữ cho nghiên cứu đọc hiểu/phân loại; chưa ưu tiên cho
  benchmark dẫn trang PDF. Mọi bản làm sạch/chia tập sau này nằm ngoài raw.

## 8. ContractNER — đã tải và kiểm tra cấu trúc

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

## 9. Bản trùng và ứng viên xóa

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

SHA-256 của bốn nhóm theo thứ tự trên:

```text
CUAD:     18fc8a33dd82875ef8f31bd70d70d4bd96572d5d9730a6ac31a71cef1200aaea
NLI HTM:  1fb78a58edc4822742d16d4ff72fa8de2e68abe291476e57c1f61677f17cfd5c
NLI TXT:  cc6266712ddba43912340a6e567de2bdf8c9252988a091f62c5df61c600fd579
MAUD:     7a84e0d4d21183ede27195bbaded6976e3ef3af05e72ad05aea0a73f4ad6a96e
```

Không phát hiện ZIP trùng hoặc cây dataset giải nén lặp trong phạm vi `data/`.
Kiểm tra này chưa bao gồm trùng gần đúng theo text, tài liệu đổi format hoặc
trùng giữa các dataset. Không có dữ liệu hóa đơn/checkpoint/cache cần chuyển
ra khỏi raw trong lần kiểm tra này.

Ở lần audit trước, ứng viên xóa duy nhất là `master_clauses.xlsx` của CUAD,
1.025.929 byte, đã chuyển từ
`data/raw/contracts/CUAD_v1/annotations/master_clauses.xlsx` vào
`data/_review_delete/cuad/master_clauses.xlsx` và xác minh SHA-256
`06bbf9f99c93db719798d503829035f3b7fd4da5f6c747b30d27cd6d4b80454b`.
Khi bắt đầu bổ sung ContractNER, thư mục review không còn tại path cũ; phiên tải
này không xóa hay khôi phục workbook. CSV là bản biểu diễn liên quan, **không
phải bản sao byte hoặc bản sao tương đương hoàn toàn**: có khác kiểu ngày và
khoảng trắng. Thông tin trên ghi nhận lịch sử, không khẳng định hiện còn bản
XLSX hoặc bản sao dự phòng.

## 10. Manifest, Git và bằng chứng kiểm tra

[`manifest.csv`](manifest.csv) là UTF-8 CSV, **1.522 dòng dữ liệu** và một dòng
header. Liệt kê từng file dataset đang giữ trong raw, bao gồm tài
liệu nguồn đi kèm. Không liệt kê chính manifest, README audit, `.gitkeep`,
workbook chờ xem xét hoặc ba member chưa giải nén.

| Cột | Ý nghĩa |
| --- | --- |
| `dataset` | `cuad`, `acord`, `contract_nli`, `maud`, `contract_ner` |
| `kind` | Loại archive hoặc file dataset được giữ lại |
| `path` | Đường dẫn tương đối từ gốc repo |
| `format`, `size_bytes`, `sha256` | Định dạng, số byte và SHA-256 của file hiện tại |
| `source_archive`, `archive_member` | Path ZIP dùng khi giải nén và member gốc (provenance lịch sử, ZIP không còn tại path cũ); trống với nguồn tải trực tiếp |
| `previous_path` | Path lịch sử trước lần audit đầu đối với file có sẵn; trống với file mới giải nén hoặc tải trực tiếp |
| `pre_cleanup_path` | Path ngay trước lần chuẩn hóa bên trong dataset ngày 17/12/2026; ánh xạ một-một sang `path` hiện tại, kể cả hai file giữ nguyên vị trí |

Đã đối chiếu manifest với mọi file payload cuối cùng, kiểm tra đường dẫn duy
nhất, kích thước/hash và nguồn giải nén. Toàn bộ file dữ liệu cũ được bảo toàn
tại path mới trong lần audit trước; README hướng dẫn được cập nhật riêng.
Raw payload và archive bị Git ignore; README, inventory và manifest được phép
track. Quy tắc review vẫn giữ nguyên cho dữ liệu review tương lai. Đầu ra dưới
`interim/`, `processed/` cũng bị ignore,
giữ ngoại lệ `.gitkeep` hiện có.

Lần chuẩn hóa ngày 17/12/2026 đối chiếu toàn bộ manifest với snapshot Git
`67435b3`: đủ 1.522 nguồn, 1.520 path thay đổi, size/SHA-256 và các cột
provenance cũ giữ nguyên. Kiểm tra lại số dòng split, ID query/corpus của
ACORD, tham chiếu TXT của MAUD và biên token span ContractNER. ContractNLI
ánh xạ được 606 nguồn; PDF ID 350 vẫn thiếu như đã ghi từ trước. CUAD giữ
510 PDF, 200 TXT và 13.823 answer span khớp context; bốn title cần mapping
và phần TXT thiếu vẫn là giới hạn ở mục 4. Các file DOCX/XLSX qua kiểm tra
ZIP CRC. Đủ 1.522 payload bị Git ignore, 29 link nội bộ tồn tại và diff
không có lỗi khoảng trắng. Kết quả xác nhận sắp xếp file; chất lượng nhãn
và benchmark: **NOT RUN**.

Validation dùng đọc JSON/CSV/TSV/DOCX/PDF tài liệu hướng dẫn, SHA-256, đối chiếu
member ZIP, `git check-ignore --no-index --stdin`, kiểm tra link nội bộ và
`git diff --check`. Phiên bổ sung chỉ tải ContractNER đã được người dùng yêu
cầu, không chạy model/API tính phí/GPU hoặc commit/push. Giữ nguyên các thay
đổi README/banner có sẵn của người dùng.

| Kiểm tra ở lần audit trước khi tải ContractNER | Kết quả lịch sử |
| --- | --- |
| File có trước task, ngoài README được viết lại | PASS: 747 file giữ nguyên byte, gồm archive, CUAD, workbook review và `.gitkeep` |
| Manifest so với toàn bộ raw payload cuối | PASS: 1.521 path duy nhất, size và SHA-256 khớp |
| File được giải nén so với member ZIP | PASS: 776 file; cả ba ZIP qua kiểm tra CRC |
| Member không giải nén | PASS: ba member vẫn trong archive, hash khớp |
| Git ignore | PASS: 1.526 path payload/probe bị ignore, năm path hướng dẫn/manifest/`.gitkeep` được phép track |
| Link nội bộ trong README chính và ba tài liệu dữ liệu | PASS: 17 đích tồn tại |
| Source/test/examples và whitespace diff | PASS: không thay đổi code, không lỗi khoảng trắng |
| Ground truth trang, benchmark và model | NOT RUN; chưa đủ mapping/nhãn đã rà |

## 11. Việc tiếp theo

Người duy trì thực hiện mốc 2 trong [roadmap](../../docs/roadmap.md): chọn một
nhóm nhỏ hợp đồng CUAD đủ nguồn và quyền dùng; tạo mapping title → PDF và
đối chiếu từng span với text/trang mà trình đọc hiện tại trả về. Khóa nhóm
hợp đồng trùng, kiểm tra gần trùng rồi mới chia tập ngoài raw. Viết/rà truy vấn
tự nhiên, cả câu không có đáp án; không dùng test để chọn prompt/model/ngưỡng.

Sau khi có ground truth dẫn trang đã xác minh, mới chạy đánh giá BM25. ACORD
phù hợp cho nhánh đánh giá ranking riêng khi cần; ContractNLI/MAUD/ContractNER
không thay thế bước kiểm chứng trang nguồn. Các blocker hiện tại là quyền
nguồn cụ thể, mapping span/trang, split theo hợp đồng và annotation chưa được
rà thủ công; không có kết quả benchmark từ task này.
