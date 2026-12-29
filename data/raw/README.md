# Dữ liệu hợp đồng

`raw/` chứa dữ liệu nguồn. Tên và vị trí file được sắp xếp cho dễ đọc; nội dung
file, ID, annotation và thành viên từng split upstream được giữ nguyên.
Dữ liệu chuyển đổi và tập đánh giá chuẩn bị sau này nằm ngoài thư mục này.

## Các dataset

| Dataset | Nội dung | Vai trò với Clausia | Trên máy |
| --- | --- | --- | --- |
| [CUAD v1](https://www.atticusprojectai.org/cuad) | 510 hợp đồng thương mại tiếng Anh, 41 nhóm điều khoản; có PDF và nhãn span. | Ưu tiên xây tập đánh giá tìm điều khoản và mở trang PDF, sau khi đối chiếu nhãn với trang gốc. | 510 PDF, 200 TXT và annotation. |
| [ACORD](https://www.atticusprojectai.org/acord) | 3.931 đoạn điều khoản, 114 truy vấn, điểm liên quan do chuyên gia đánh giá. | Nghiên cứu xếp hạng điều khoản trên corpus; không có PDF hoặc số trang. | Corpus, truy vấn, 126.659 qrels và biến thể truy vấn. |
| [ContractNLI](https://stanfordnlp.github.io/contract-nli/) | 607 thỏa thuận bảo mật, 17 giả thuyết, nhãn suy luận và evidence span. | Nghiên cứu suy luận và định vị bằng chứng; cần ánh xạ span về trang PDF. | Có text/nhãn cho 607 tài liệu, 606 file nguồn; thiếu một PDF nguồn. |
| [MAUD v1](https://www.atticusprojectai.org/maud) | 152 hợp đồng sáp nhập, 92 câu hỏi; 39.231 dòng nhãn. | Nghiên cứu đọc hiểu và phân loại; có TXT, không có PDF/trang. | 152 TXT và ba CSV upstream. |
| [ContractNER](https://huggingface.co/datasets/agilelab-org/ContractNER_Dataset) | 3.399 đoạn hợp đồng tiếng Anh, 18 loại thực thể; annotation theo vị trí token. | Thử nghiệm nhận diện thực thể như các bên, ngày hiệu lực và số tiền. | Đã tải: 3.241 train, 158 test; khoảng 5,62 MiB. |

## Cấu trúc bên trong mỗi dataset

- `documents/`: tài liệu nguồn; chia `pdf/`, `text/`, `html/` khi có nhiều
  định dạng. ACORD giữ corpus các đoạn trong `documents/corpus.jsonl`.
- `annotations/`: nhãn, câu hỏi, qrels và file dữ liệu đã được upstream chia
  tập. Một số JSON/JSONL chứa cả text lẫn nhãn; giữ nguyên trong nhóm này.
- `documentation/`: README, datasheet, giấy phép và điều khoản từ nguồn.

Chỉ tạo nhóm có dữ liệu. ContractNER không có bộ tài liệu nguồn tách riêng,
nên có `annotations/` và `documentation/`.

```text
data/raw/
├── datasets/
│   ├── acord/
│   │   ├── documents/
│   │   │   └── corpus.jsonl
│   │   ├── annotations/
│   │   │   ├── queries.jsonl
│   │   │   ├── query_variants.tsv
│   │   │   └── qrels/           # train.tsv, validation.tsv, test.tsv
│   │   └── documentation/
│   │       └── readme.docx
│   ├── contract_ner/
│   │   ├── annotations/        # train.jsonl, test.jsonl, labels.json
│   │   └── documentation/
│   │       └── readme.md
│   ├── contract_nli/
│   │   ├── documents/
│   │   │   ├── pdf/            # 374 PDF
│   │   │   ├── text/           # 119 TXT
│   │   │   └── html/           # 113 HTM
│   │   ├── annotations/        # train.json, validation.json, test.json
│   │   └── documentation/      # readme.md, LICENSE, TERMS
│   ├── cuad/
│   │   ├── documents/
│   │   │   ├── pdf/            # 510 PDF, đặt trực tiếp tại đây
│   │   │   └── text/           # 200 TXT, đặt trực tiếp tại đây
│   │   ├── annotations/
│   │   │   ├── master_clauses.csv
│   │   │   ├── squad_annotations.json
│   │   │   └── category_reports/  # 28 XLSX, tên snake_case
│   │   └── documentation/      # readme.txt, datasheet.pdf
│   └── maud/
│       ├── documents/
│       │   └── text/           # 152 TXT
│       ├── annotations/        # train.csv, validation.csv, test.csv
│       └── documentation/      # readme.docx, datasheet.docx
├── README.md
├── DATA_INVENTORY.md
└── manifest.csv
```

Tên thư mục và báo cáo dùng `snake_case`; README/datasheet dùng tên ngắn thống
nhất. Tên file hợp đồng và các trường tên/ID bên trong annotation được giữ
nguyên để đối chiếu. Các lớp `Part_*`, `upstream_files/`, `raw/`, `data/` và
`supplemental materials/` bên trong dataset đã được thay bằng nhóm chức năng.

| Dataset | Tên upstream | Vị trí cục bộ hiện tại |
| --- | --- | --- |
| ACORD | `qrels/valid.tsv` | `annotations/qrels/validation.tsv` |
| ContractNLI | `dev.json` | `annotations/validation.json` |
| MAUD | `MAUD_train.csv`, `MAUD_dev.csv`, `MAUD_test.csv` | `annotations/train.csv`, `annotations/validation.csv`, `annotations/test.csv` |

Đây là đổi tên các split có sẵn, chưa chia lại dữ liệu. Khi dùng loader
upstream, trỏ tới các path cục bộ này; cây thư mục đã khác gói phát hành gốc.
Với ContractNLI, tìm basename của `file_name` trong `documents/` theo định dạng.

Payload nằm ngoài Git. Chỉ hướng dẫn, kiểm kê và manifest được phép track.
`manifest.csv` ghi path hiện tại, size, SHA-256, nguồn archive/member, path
lịch sử và `pre_cleanup_path` để tra vị trí ngay trước lần chuẩn hóa này.

## Đọc trước khi sử dụng

- [Kiểm kê chi tiết](DATA_INVENTORY.md): schema, split, giấy phép, độ đầy đủ,
  các bản trùng và giới hạn đánh giá.
- [Manifest file](manifest.csv): 1.522 dòng dữ liệu, tương ứng 1.522 file
  trong `datasets/`; không chứa nội dung hợp đồng.

Đã đối chiếu SHA-256 trước/sau cho đủ 1.522 file, tổng 437.913.093 byte;
không thay đổi byte hoặc xóa file nguồn. Đã bỏ 72 thư mục cũ sau khi chuyển
hết nội dung. Các bản trùng được nhãn tham chiếu bằng ID khác nhau vẫn giữ;
28 XLSX CUAD phục vụ đối chiếu nhãn, chưa xác nhận tương đương hoàn toàn với
CSV/JSON. Không phát hiện cache, file tải dở hay bản xuất dư có thể xóa an toàn.

Ba ZIP gốc và thư mục review của lần kiểm kê trước không còn tại các path cũ;
inventory giữ metadata lịch sử.

Các split upstream được giữ nguyên. ContractNLI có một cặp file giống hệt nhau
ở train/test; MAUD có 152 mã hợp đồng cùng xuất hiện ở cả ba tập. Chưa dùng
những split này để chọn model hoặc công bố kết quả. Chưa dataset nào có ánh xạ
span → trang PDF đã được Clausia kiểm chứng.

ContractNER được đếm trực tiếp từ JSONL: tổng 3.399 đoạn, khác số 3.240 trong
card. Có ID lặp trong test và giữa train/test; khi xử lý cần phân biệt split
và số dòng, không dùng `id` làm khóa toàn cục. Chưa phát hiện text giống hệt
nhau giữa hai split; chưa kiểm tra độc lập theo hợp đồng gốc.

Dữ liệu chuyển đổi sau này đặt trong `data/interim/`; tập đánh giá đã chuẩn bị
đặt trong `data/processed/`. Chưa tạo `interim/` vì chưa có đầu ra chuyển đổi.
Xem [mốc tạo tập đánh giá](../../docs/roadmap.md) trước khi thực hiện.
