# Papers và hướng giải pháp

Clausia hỗ trợ người đọc đối chiếu điều khoản với hợp đồng gốc. Baseline hiện tại
dùng BM25 để tìm đoạn trong PDF có lớp chữ hoặc TXT. Các nghiên cứu dưới đây
giúp chọn bước cải tiến dựa trên lỗi tìm kiếm, lỗi đọc trang hoặc lỗi dẫn nguồn.

## Truy xuất và xếp hạng đoạn

BM25 kết hợp tần suất từ, độ hiếm của từ và độ dài đoạn. Một câu hỏi dùng
cụm *cancel the agreement* có thể bỏ sót điều khoản dùng *right of termination*.
Sau khi có tập truy vấn đã xác minh, có thể thử một cross-encoder xếp hạng lại
các đoạn do BM25 tìm được. Đo riêng tỷ lệ có đáp án trong tập ứng viên và thứ
hạng sau khi xếp lại. Nếu đoạn đúng đã bị loại ở bước tìm ứng viên, reranker
không thể đưa nó trở lại. [The Probabilistic Relevance Framework: BM25 and Beyond](https://doi.org/10.1561/1500000019) · [Passage Re-ranking with BERT](https://arxiv.org/abs/1901.04085)

## Bài toán và dữ liệu

**CUAD** là điểm khởi đầu cho contract clause extraction: 41 loại clause trên
các hợp đồng thương mại, với annotation span. Đọc paper
[CUAD: An Expert-Annotated NLP Dataset for Legal Contract Review](https://arxiv.org/abs/2103.06268)
và [repository chính thức](https://github.com/The-Atticus-Project/cuad).
Trước khi dùng, xác minh điều khoản dữ liệu, release, split và cách annotation
được ánh xạ; nhãn không tự chứng minh chất lượng sản phẩm.

## OCR và layout

1. Dựng luồng tài liệu nhiều trang: render từng trang, lưu số trang và transform
   tọa độ, sau đó nối OCR text với geometry và thứ tự đọc.
2. Bắt đầu từ baseline OCR/layout riêng; đo character/word recognition, page
   coverage và khả năng giữ đúng đoạn dài. CUAD có text/PDF annotation nhưng
   không mặc nhiên cung cấp ground truth OCR cho ảnh render.
3. Dùng CUAD clause span để dựng bước tìm đoạn và gán category khi licensing,
   split và mapping đã được review. So sánh từng stage để biết lỗi bắt nguồn từ
   OCR, layout hay KIE.

Tham khảo [LayoutLMv3](https://arxiv.org/abs/2204.08387) cùng
[code Microsoft UniLM](https://github.com/microsoft/unilm/tree/master/layoutlmv3)
cho cách kết hợp text, box và hình ảnh; dùng như hướng thử nghiệm, không phải
model đã chọn. Với văn bản pháp lý dài, xem
[Longformer](https://arxiv.org/abs/2004.05150) và
[implementation](https://github.com/allenai/longformer) để hiểu attention trên
context dài.

## VLM đọc thẳng tài liệu

Đánh giá VLM trên cùng input, clause taxonomy, validation split và tiêu chí
evidence như pipeline OCR. Prompt phải yêu cầu clause text nguyên văn, category,
trang nguồn, và cách biểu diễn trường hợp không tìm thấy. Parser chỉ nhận output
có cấu trúc hợp lệ; prompt/model confidence không được coi là bằng chứng.

[ContractNLI](https://arxiv.org/abs/2110.01799) là nguồn tham khảo cho việc
đánh giá câu hỏi pháp lý có evidence trên hợp đồng. Task của paper khác với
CUAD clause extraction nên chỉ tái sử dụng các ý tưởng về evidence và protocol
sau khi làm rõ mapping. Model/VLM candidate cần được shortlist và đo trên
validation; chưa chọn Qwen hay bất kỳ checkpoint/provider nào.

Thứ tự thí nghiệm, điều kiện dùng CUAD và tiêu chí chọn một cải tiến cho
phiên bản tiếp theo nằm trong [lộ trình](roadmap.md).

## Đọc theo lab

| Lab | Paper |
| --- | --- |
| Trước lab 1 | [LegalBench-RAG](https://arxiv.org/abs/2408.10343): cùng bài toán với Clausia |
| 1 | [BEIR](https://arxiv.org/abs/2104.08663): đánh giá truy xuất trên nhiều miền |
| 3 | [Sentence-BERT](https://arxiv.org/abs/1908.10084), [DPR](https://arxiv.org/abs/2004.04906), [BGE-M3](https://arxiv.org/abs/2402.03216) |
| 4 | [Passage Re-ranking with BERT](https://arxiv.org/abs/1901.04085), [ColBERT](https://arxiv.org/abs/2004.12832) |
| 5 | [CRNN](https://arxiv.org/abs/1507.05717), [DBNet](https://arxiv.org/abs/1911.08947) |
| 6 | [LayoutLMv3](https://arxiv.org/abs/2204.08387), [DocLayNet](https://arxiv.org/abs/2206.01062) |
| 7 | [BERT](https://arxiv.org/abs/1810.04805), [ModernBERT](https://arxiv.org/abs/2412.13663) |
| 8 | [ContractNLI](https://arxiv.org/abs/2110.01799), [On Calibration of Modern Neural Networks](https://arxiv.org/abs/1706.04599) |
| 9 | [RAG](https://arxiv.org/abs/2005.11401), [RAGAS](https://arxiv.org/abs/2309.15217), [Lost in the Middle](https://arxiv.org/abs/2307.03172), [LLM làm giám khảo](https://arxiv.org/abs/2306.05685) |
| 10 | [LoRA](https://arxiv.org/abs/2106.09685), [QLoRA](https://arxiv.org/abs/2305.14314) |
| 11 | [Donut](https://arxiv.org/abs/2111.15664), [ColPali](https://arxiv.org/abs/2407.01449) |
| 12 | [ReAct](https://arxiv.org/abs/2210.03629), [vLLM/PagedAttention](https://arxiv.org/abs/2309.06180), [Indirect Prompt Injection](https://arxiv.org/abs/2302.12173) |
| 13 | [LoRA](https://arxiv.org/abs/2106.09685), [QLoRA](https://arxiv.org/abs/2305.14314) |
