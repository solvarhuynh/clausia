# Dữ liệu: đủ gì, thiếu gì

Kiểm tra ngày 29/12/2026 trên 5 dataset, khoảng 424 MB. Chi tiết từng bộ nằm trong
[kiểm kê](../data/raw/DATA_INVENTORY.md). Chưa tải thêm dataset nào trong danh sách dưới đây.

## Đã đủ

Tìm kiếm, phân loại điều khoản, NER, NLI và xếp hạng trên hợp đồng **tiếng Anh**: lab 1–4, 7, 8 và 10. Lab 5 dùng được PDF CUAD để tạo
trang giả scan.

## Có nhưng yếu

| Dataset | Vấn đề | Cách dùng |
| --- | --- | --- |
| ACORD | Validation chỉ có 6 truy vấn | Tách thêm từ train để chọn cấu hình |
| ContractNER | Test 158 đoạn, không có ID hợp đồng | Báo khoảng tin cậy |
| ContractNLI | Một cặp file trùng giữa train và test | Bỏ cặp đó |
| MAUD | Cả 152 hợp đồng xuất hiện ở ba tập; 121 dòng validation và 69 dòng test trùng cả đoạn lẫn câu hỏi với train | Phải tự chia lại theo hợp đồng |
| CUAD | 510 PDF đều có lớp chữ | Không thay được bản scan thật |

## Thừa

Không có gì gây hại, nên giữ nguyên. Có thể bỏ khi cần dung lượng:

- **MAUD, 170 MB:** chưa lab nào dùng.
- **200 TXT của CUAD, 10 MB:** cả 200 file có cùng nội dung với JSON sau khi bỏ khoảng trắng và dấu câu.

## Thiếu

1. **Hợp đồng tiếng Việt có nhãn.** Mình không tìm thấy bộ công khai nào tương đương CUAD. Đây là phần có giá trị nhất
   nhóm có thể tự làm. [Kế hoạch](#kế-hoạch-gán-nhãn-tiếng-việt)
2. **Trang scan thật.** Kiểm một trang mỗi file trong 884 PDF, chỉ 5 trang là ảnh phủ gần kín. Cần khoảng 50 trang tự in rồi chụp
   hoặc scan.
3. **Câu hỏi tự nhiên có đáp án và câu không có đáp án** cho lab 9.
4. **Tin nhắn chat** để train bộ chọn chức năng ở [lab 13](../labs/13_chat_router/README.md).
5. **Cặp bản duyệt và bản scan có chỗ sửa biết trước** cho lab 15. Làm từ chính 30 hợp đồng ở mục 1.
6. **Bảng, chữ ký và con dấu có vị trí** cho lab 14. Ký và đóng dấu giả lên bản in, không dùng con dấu của công ty thật.

## Kế hoạch gán nhãn tiếng Việt

PLANNED. Trang và Nghĩa cùng làm trong mốc M1–M3.

1. **Chọn 30 hợp đồng mẫu:** 10 dịch vụ, 10 mua bán hoặc thuê, 10 lao động. Ghi nguồn và quyền sử dụng của từng bản. Thay mọi tên người,
   công ty, mã số và địa chỉ bằng tên tự đặt.
2. **Viết hướng dẫn gán nhãn** cho 10 loại: chấm dứt, tự động gia hạn, phạt và bồi thường, giới hạn trách nhiệm, chậm thanh toán, bảo mật,
   chuyển nhượng, sở hữu trí tuệ, giải quyết tranh chấp, luật áp dụng. Mỗi loại có hai ví dụ đúng và một ví dụ dễ nhầm.
3. **Cả hai gán riêng cùng 10 bản**, không xem của nhau. Tính Cohen's kappa trên từng câu và F1 giữa hai người trên vị trí đoạn. Kappa dưới
   0,7 thì sửa hướng dẫn rồi gán lại.
4. **Chia đôi 20 bản còn lại.** Người kia kiểm ngẫu nhiên 20% số nhãn.
5. **Chia theo hợp đồng:** 20 bản validation, 10 bản test, mỗi loại hợp đồng có mặt ở cả hai tập. Cất tập test tới lần đánh giá cuối.

Lưu nhãn theo [định dạng đánh giá](results.md#đo-trên-hợp-đồng-của-bạn) để chạy được ngay, với offset tính trên văn bản NFC.

30 hợp đồng đủ để thấy lỗi lớn và chọn hướng, chưa đủ để công bố một con số chính xác. Luôn báo kèm khoảng tin cậy theo hợp đồng.

## Nên tải thêm

| Ưu tiên | Dataset | Dung lượng | Giấy phép | Dùng cho |
| --- | --- | --- | --- | --- |
| 1 | [LegalBench-RAG](https://huggingface.co/datasets/awinml/legalbench-rag) | 90 MB | MIT cho câu hỏi; tài liệu theo nguồn gốc | 6.889 câu hỏi có vị trí đáp án, lab 9 |
| 1 | [LexGLUE: LEDGAR](https://huggingface.co/datasets/coastalcph/lex_glue) | 28 MB | CC BY 4.0 | 80.000 điều khoản, 100 loại, lab 8 |
| 1 | [Zalo Legal Retrieval](https://huggingface.co/datasets/GreenNode/zalo-ai-legal-text-retrieval-vn) | 150 MB | MIT | Chọn embedding tiếng Việt, lab 3 |
| 2 | [UTS_VLC](https://huggingface.co/datasets/undertheseanlp/UTS_VLC) | Chưa kiểm | MIT | Toàn văn luật Việt Nam để tra cứu |
| 2 | [ViLegalNLI](https://huggingface.co/datasets/ntphuc149/ViLegalNLI) | Chưa kiểm | Apache-2.0, cần đồng ý điều khoản | NLI tiếng Việt, lab 8 |
| 2 | [olmOCR-bench](https://huggingface.co/datasets/allenai/olmOCR-bench) | 360 MB | ODC-BY | Chấm OCR, lab 5 và 11 |
| 3 | [VLegal-Bench](https://huggingface.co/datasets/CMC-OPENAI/VLegal-Bench) | 70 MB | CC BY-NC-ND | 234 câu về hợp đồng bất công, chỉ để đo |
| 3 | [DocLayNet v1.2](https://huggingface.co/datasets/docling-project/DocLayNet-v1.2) | 40 GB | CDLA-Permissive-1.0 | Chỉ tải một phần, lab 6 |

LegalBench-RAG lấy tài liệu từ CUAD, ContractNLI và MAUD. Phải áp dụng cùng phép chia tập của Clausia, nếu không hợp đồng test sẽ lọt
vào lúc chọn cấu hình.

**Không nên tải:** `chenghao/sec-material-contracts` (40 GB), `eloukas/edgar-corpus` (41 GB), `bsmock/pubtables-1m` (117 GB). Chúng dành
cho pretrain, vượt quá nhu cầu và ngân sách của dự án.
