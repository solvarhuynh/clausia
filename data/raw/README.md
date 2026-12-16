# Dữ liệu thô

Raw giữ các file nguồn của dataset, được gom theo domain và mục đích sử dụng.
Không tạo train/validation/test split, sửa annotation hay sinh dữ liệu xử lý
trong thư mục này.

## CUAD v1

```text
data/raw/contracts/CUAD_v1/
├── documents/
│   ├── pdf/                         # 510 hợp đồng gốc, chia Part_I/II/III
│   └── text/                        # 200 bản text có sẵn, chia Part_I/II
├── annotations/
│   ├── squad_annotations.json       # 510 hợp đồng, câu hỏi/đoạn nhãn/span
│   ├── master_clauses.csv           # bảng 83 cột; bản bảng chính
│   ├── master_clauses.xlsx          # bản Excel tương ứng; dư thừa, cần xóa
│   └── category_reports/            # 28 báo cáo nhãn Excel theo điều khoản
└── documentation/
    └── upstream_files/              # README và datasheet đi kèm nguồn
```

JSON phù hợp để đọc nhãn theo dạng SQuAD và offset câu trả lời; CSV thuận tiện
để xem 41 nhóm điều khoản theo từng hợp đồng. Các báo cáo Excel bổ sung góc
nhìn theo nhóm nhãn. PDF là tài liệu nguồn để kiểm tra nội dung và trang; TXT
là bản văn bản có sẵn cho một phần hợp đồng. Thư mục hiện có 510 PDF và 200
TXT; không tự suy ra TXT còn thiếu hoặc tạo chúng trong raw.

`master_clauses.xlsx` chứa cùng bảng với CSV nhưng là bản trình bày thay thế;
upstream khuyến nghị CSV làm điểm bắt đầu. So sánh nội dung cho thấy bản XLSX
đổi kiểu ngày và cắt khoảng trắng ở một số câu trả lời. Không dùng bản này làm
nguồn chuẩn; xóa thủ công nếu không cần bản Excel.

Raw payload không được đưa vào Git. Dataset hiện diện cục bộ chưa đồng nghĩa
license, annotation hay ground truth đã được xác minh. Xem
[lộ trình dữ liệu và đánh giá](../../docs/roadmap.md) trước khi tạo processed
data hoặc split.
