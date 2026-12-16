# Papers và hướng giải pháp

DocAI hỗ trợ người đọc đối chiếu điều khoản với hợp đồng gốc. Baseline hiện tại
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

## Track A — OCR/layout rồi trích xuất clause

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

## Track B — VLM/native document understanding

Đánh giá VLM trên cùng input, clause taxonomy, validation split và tiêu chí
evidence như Track A. Prompt phải yêu cầu clause text nguyên văn, category,
trang nguồn, và cách biểu diễn trường hợp không tìm thấy. Parser chỉ nhận output
có cấu trúc hợp lệ; prompt/model confidence không được coi là bằng chứng.

[ContractNLI](https://arxiv.org/abs/2110.01783) là nguồn tham khảo cho việc
đánh giá câu hỏi pháp lý có evidence trên hợp đồng. Task của paper khác với
CUAD clause extraction nên chỉ tái sử dụng các ý tưởng về evidence và protocol
sau khi làm rõ mapping. Model/VLM candidate cần được shortlist và đo trên
validation; chưa chọn Qwen hay bất kỳ checkpoint/provider nào.

Thứ tự thí nghiệm, điều kiện dùng CUAD và tiêu chí chọn một cải tiến cho
phiên bản tiếp theo nằm trong [lộ trình cá nhân](roadmap.md).
