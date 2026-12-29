# Dữ liệu: đủ gì, thiếu gì

Kiểm tra ngày 29/12/2026 trên 5 dataset, khoảng 424 MB. Chi tiết từng bộ nằm trong
[kiểm kê](../data/raw/DATA_INVENTORY.md). Chưa tải thêm dataset nào trong danh sách dưới đây.

## Đã đủ

Tìm kiếm, phân loại điều khoản, NER, NLI và xếp hạng trên hợp đồng **tiếng Anh**: lab 1–4, 7, 8 và 10.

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

1. **Hợp đồng tiếng Việt có nhãn.** Mình không tìm thấy bộ công khai nào tương đương CUAD. Đây là phần có giá trị nhất bạn có thể tự
   làm: 30 hợp đồng mẫu (thuê nhà, lao động, dịch vụ), xóa tên thật, gán nhãn 10 loại điều khoản và viết câu hỏi có đáp án.
2. **Trang scan thật.** Kiểm một trang mỗi file trong 884 PDF, chỉ 5 trang là ảnh phủ gần kín. Cần khoảng 50 trang tự in rồi chụp
   hoặc scan.
3. **Câu hỏi tự nhiên có đáp án và câu không có đáp án** cho lab 9.
4. **Tin nhắn chat** để train bộ chọn chức năng ở [lab 13](../labs/13_chat_router/README.md).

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
