# Dữ liệu hợp đồng

`raw/` chứa dữ liệu nguồn. Tên và vị trí file được sắp xếp cho dễ đọc; nội dung
file, ID, annotation và thành viên từng split upstream được giữ nguyên.
Dữ liệu chuyển đổi và tập đánh giá chuẩn bị sau này nằm ngoài thư mục này.

## Các dataset

| Dataset | Nội dung | Dùng cho |
| --- | --- | --- |
| [CUAD v1](https://www.atticusprojectai.org/cuad) | 510 hợp đồng thương mại tiếng Anh, 41 nhóm điều khoản, có PDF và vị trí nhãn | Tìm điều khoản, chia đoạn, phân loại, tạo trang giả scan |
| [ACORD](https://www.atticusprojectai.org/acord) | 3.931 đoạn điều khoản, 114 truy vấn, điểm liên quan do chuyên gia chấm | Xếp hạng điều khoản |
| [ContractNLI](https://stanfordnlp.github.io/contract-nli/) | 607 thỏa thuận bảo mật, 17 giả thuyết, nhãn suy luận và bằng chứng | Suy luận trên điều khoản |
| [MAUD v1](https://www.atticusprojectai.org/maud) | 152 hợp đồng sáp nhập, 92 câu hỏi | Đọc hiểu; chưa lab nào dùng |
| [ContractNER](https://huggingface.co/datasets/agilelab-org/ContractNER_Dataset) | 3.399 đoạn hợp đồng, 18 loại thực thể | Trích các bên, ngày, số tiền |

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

## Đọc trước khi sử dụng

- [Kiểm kê](DATA_INVENTORY.md): schema, split, giấy phép, bản trùng và giới hạn đánh giá của từng dataset. Mọi số liệu nằm ở đó.
- [Manifest](manifest.csv): path, SHA-256 và nguồn gốc của từng file.
- [Dữ liệu còn thiếu](../../docs/data-gaps.md): lab nào dùng được dataset nào, và cần tự làm thêm gì.

Các split upstream được giữ nguyên, kể cả chỗ rò rỉ giữa train và test của ContractNLI và MAUD. Loại phần trùng trước khi dùng để chọn model
hoặc báo kết quả.

Dữ liệu chuyển đổi đặt trong `data/interim/`; tập đánh giá đã chuẩn bị đặt trong `data/processed/`.
