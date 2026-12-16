# Dữ liệu hợp đồng

`raw/` giữ nguyên dữ liệu nguồn: archive tải về và nội dung được giải nén có
chọn lọc. Không sửa annotation, tạo split mới hay sinh đầu vào đánh giá tại đây.

## Các dataset

| Dataset | Nội dung | Vai trò với DocAI | Trên máy |
| --- | --- | --- | --- |
| [CUAD v1](https://www.atticusprojectai.org/cuad) | 510 hợp đồng thương mại tiếng Anh, 41 nhóm điều khoản; có PDF và nhãn span. | Ưu tiên xây tập đánh giá tìm điều khoản và mở trang PDF, sau khi đối chiếu nhãn với trang gốc. | 510 PDF, 200 TXT và annotation. |
| [ACORD](https://www.atticusprojectai.org/acord) | 3.931 đoạn điều khoản, 114 truy vấn, điểm liên quan do chuyên gia đánh giá. | Nghiên cứu xếp hạng điều khoản trên corpus; không có PDF hoặc số trang. | Đã giải nén có chọn lọc. |
| [ContractNLI](https://stanfordnlp.github.io/contract-nli/) | 607 thỏa thuận bảo mật, 17 giả thuyết, nhãn suy luận và evidence span. | Nghiên cứu suy luận và định vị bằng chứng; cần ánh xạ span về trang PDF. | Có text/nhãn cho 607 tài liệu, 606 file nguồn; thiếu một PDF nguồn. |
| [MAUD v1](https://www.atticusprojectai.org/maud) | 152 hợp đồng sáp nhập, 92 câu hỏi; 39.231 dòng nhãn. | Nghiên cứu đọc hiểu và phân loại; có TXT, không có PDF/trang. | Đã giải nén có chọn lọc. |
| [ContractNER](https://huggingface.co/datasets/agilelab-org/ContractNER_Dataset) | 3.399 đoạn hợp đồng tiếng Anh, 18 loại thực thể; annotation theo vị trí token. | Thử nghiệm nhận diện thực thể như các bên, ngày hiệu lực và số tiền. | Đã tải: 3.241 train, 158 test; khoảng 5,62 MiB. |

## Cấu trúc cục bộ

```text
data/
├── raw/
│   ├── datasets/
│   │   ├── cuad/
│   │   │   ├── documents/        # pdf/ và text/, giữ các phần/thư mục gốc
│   │   │   ├── annotations/      # JSON SQuAD, CSV chính, category_reports/
│   │   │   └── documentation/    # upstream_files/: README và datasheet
│   │   ├── acord/               # corpus.jsonl, queries.jsonl, qrels/,
│   │   │                        # supplemental materials/ và README gốc
│   │   ├── contract_nli/        # train/dev/test.json, raw/, LICENSE, TERMS
│   │   ├── maud/                # MAUD_train/dev/test.csv, contracts/, DOCX
│   │   └── contract_ner/        # README.md, labels.json, data/train.jsonl,
│   │                            # data/test.jsonl; file gốc từ Hugging Face
│   ├── README.md
│   ├── DATA_INVENTORY.md
│   └── manifest.csv
└── processed/
    └── .gitkeep
```

Payload nằm ngoài Git. Chỉ hướng dẫn, kiểm kê và manifest được phép
track. `manifest.csv` ghi từng file giữ lại trong raw cùng kích thước, SHA-256
và nguồn archive/member hoặc vị trí trước khi di chuyển.

## Đọc trước khi sử dụng

- [Kiểm kê chi tiết](DATA_INVENTORY.md): schema, split, giấy phép, độ đầy đủ,
  các bản trùng và giới hạn đánh giá.
- [Manifest file](manifest.csv): 1.522 dòng dữ liệu, tương ứng 1.522 file
  trong `datasets/`; không chứa nội dung hợp đồng.

Ba ZIP gốc và thư mục review của lần kiểm kê trước không còn tại các path cũ.
Inventory giữ metadata lịch sử; manifest chỉ liệt kê file hiện còn trong raw.

Các split upstream được giữ nguyên. ContractNLI có một cặp file giống hệt nhau
ở train/test; MAUD có 152 mã hợp đồng cùng xuất hiện ở cả ba tập. Chưa dùng
những split này để chọn model hoặc công bố kết quả. Chưa dataset nào có ánh xạ
span → trang PDF đã được DocAI kiểm chứng.

ContractNER được đếm trực tiếp từ JSONL: tổng 3.399 đoạn, khác số 3.240 trong
card. Có ID lặp trong test và giữa train/test; khi xử lý cần phân biệt split
và số dòng, không dùng `id` làm khóa toàn cục. Chưa phát hiện text giống hệt
nhau giữa hai split; chưa kiểm tra độc lập theo hợp đồng gốc.

Dữ liệu chuyển đổi sau này đặt trong `data/interim/`; tập đánh giá đã chuẩn bị
đặt trong `data/processed/`. Chưa tạo `interim/` vì chưa có đầu ra chuyển đổi.
Xem [mốc tạo tập đánh giá](../../docs/roadmap.md) trước khi thực hiện.
