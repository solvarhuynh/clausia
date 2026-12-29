# Chọn model bằng số đo

**Chưa model nào được chọn.** Mọi model dưới đây là ứng viên và chưa chạy trong Clausia. Giấy phép và dung lượng lấy từ Hugging Face
API và Ollama ngày 29/12/2026.

## Vì sao không lấy luôn model mới nhất

Model mới nhất luôn được đưa vào so sánh, nhưng phải thắng trên việc của Clausia mới được dùng. Nó có thể không hợp vì:

- **Không có bản nhỏ.** Qwen4 chỉ có bản 35B, 37 GB trên Ollama, lớn hơn 28 GB RAM của máy. Qwen3.8 nhỏ nhất là 27B, 18 GB.
  Qwen3.5 là thế hệ Qwen mới nhất có bản chính thức dưới 5B.
- **Giấy phép, ngôn ngữ hoặc tốc độ trên CPU không phù hợp.**
- **Điểm benchmark chung không nói về việc chọn 1 trong 7 chức năng bằng tiếng Việt.**

Model cũ vẫn có mặt làm **mốc**: không có mốc thì không biết model mới hơn bao nhiêu.

## Cách chọn

1. **Lọc điều kiện cứng:** giấy phép dùng được, vừa RAM, hỗ trợ tiếng Việt khi việc đó cần.
2. **Lập danh sách** gồm một baseline không dùng model, một model thế hệ trước, và các model mới nhất của ít nhất ba hãng.
3. **Chạy cùng đề, cùng prompt, cùng máy.** Ghi chất lượng, p50, p95 và số lần lỗi.
4. **Kiểm định theo cặp.** Chênh lệch có thể do may rủi thì chọn model nhỏ và nhanh hơn.
5. **Đo một lần trên tập test** chưa từng dùng để chọn.
6. **Ghi vào [results.md](results.md)**, kể cả model thua, kèm lý do loại.

## Vòng 1: chọn chức năng cho trợ lý chat

| Ứng viên | Ra mắt | Tải về | Giấy phép | Lý do có mặt |
| --- | --- | ---: | --- | --- |
| Luật | — | 0 | — | Baseline, accuracy 0,608 |
| `qwen3:1.7b` | 04/2025 | 1,4 GB | Apache-2.0 | Thế hệ trước |
| `functiongemma:270m` | 10/2025 | 0,3 GB | Gemma | Nhỏ nhất, làm riêng cho gọi hàm |
| `qwen3.5:0.8b` | 02/2026 | 1,3 GB | Apache-2.0 | Qwen nhỏ mới nhất |
| `qwen3.5:2b` | 02/2026 | 2,7 GB | Apache-2.0 | Qwen nhỏ mới nhất |
| `qwen3.5:4b` | 02/2026 | 3,3 GB | Apache-2.0 | Trần chất lượng cỡ nhỏ |
| `gemma4:e2b` | 03/2026 | 4,6 GB | Apache-2.0 | Hãng khác |
| `granite4.2:3b` | 08/2026 | 2,2 GB | Apache-2.0 | Hãng khác |
| `lfm3:1.7b` | 10/2026 | 1,1 GB | Giấy phép riêng, phải đọc | Mới nhất trong nhóm, có tiếng Việt |

```powershell
.\.venv\Scripts\python -m clausia.evaluation.routing --model qwen3:1.7b --model functiongemma:270m --model qwen3.5:0.8b --model qwen3.5:2b --model qwen3.5:4b --model gemma4:e2b --model granite4.2:3b --model lfm3:1.7b
```

Lệnh in bảng so sánh và lưu dự đoán từng câu vào `runs/routing/`. Cột p so mỗi model với luật bằng kiểm định McNemar.

Tập 79 câu này dùng để **chọn** model. Với 79 câu, sai số 95% của accuracy khoảng ±10 điểm phần trăm, nên chỉ thấy được khác biệt lớn.
Model thắng còn phải được đo trên tập test riêng do người thật viết.

## Các việc khác

| Việc | Lab | Mốc | Ứng viên mới |
| --- | --- | --- | --- |
| Embedding | 3 | BM25; [bge-small-en-v1.5](https://huggingface.co/BAAI/bge-small-en-v1.5) (2023), [bge-m3](https://huggingface.co/BAAI/bge-m3) (2024), MIT | [embeddinggemma-2](https://huggingface.co/google/embeddinggemma-2) (09/2026), Apache-2.0; [harrier-0.6b](https://huggingface.co/microsoft/harrier-oss-v1-0.6b) (03/2026), MIT; [Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) (06/2025); [Vietnamese_Embedding_v2](https://huggingface.co/AITeamVN/Vietnamese_Embedding_v2) (04/2025) |
| Rerank | 4 | Không rerank; [ms-marco-MiniLM-L6-v2](https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2) (2022), [bge-reranker-v2-m3](https://huggingface.co/BAAI/bge-reranker-v2-m3) (2024) | [hs-rerank-1](https://huggingface.co/hindsight-ai/hs-rerank-1) (10/2026), MIT, có bản int8 cho CPU, không công bố tiếng Việt; [Qwen3-Reranker-0.6B](https://huggingface.co/Qwen/Qwen3-Reranker-0.6B) (05/2025) |
| OCR | 5 | [PP-OCRv6 medium](https://huggingface.co/PaddlePaddle/PP-OCRv6_medium_rec), Apache-2.0, 0,14 GB cho cả hai model | [SenOCR-Vi](https://huggingface.co/VietAlphaLabs/SenOCR-Vi), Apache-2.0, 959M, chuyên tiếng Việt |
| Layout | 6 | [docling-layout-heron](https://huggingface.co/docling-project/docling-layout-heron), Apache-2.0, 43M | [PP-DocLayoutV3](https://huggingface.co/PaddlePaddle/PP-DocLayoutV3) |
| Bảng | 14 | [table-transformer v1.1](https://huggingface.co/microsoft/table-transformer-structure-recognition-v1.1-all), MIT, 29M | — |
| Chữ ký | 14 | [yolos-tiny-signature](https://huggingface.co/mdefrance/yolos-tiny-signature-detection), Apache-2.0, 6M | — |
| NER | 7 | [ModernBERT-base](https://huggingface.co/answerdotai/ModernBERT-base), Apache-2.0, 150M | [gliner2.5-multi](https://huggingface.co/fastino/gliner2.5-multi-v1), không cần train, làm mốc |
| Phân loại điều khoản | 8 | TF-IDF + logistic regression; ModernBERT-base | [legal-bert](https://huggingface.co/nlpaueb/legal-bert-base-uncased), CC BY-SA 4.0 |
| NLI | 8 | [nli-deberta-v3-small](https://huggingface.co/cross-encoder/nli-deberta-v3-small), Apache-2.0 | [mDeBERTa-xnli](https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7), MIT, đa ngữ |
| Đọc ảnh trang | 11 | [granite-docling-258M](https://huggingface.co/ibm-granite/granite-docling-258M), Apache-2.0 | [Qwen3-VL-2B](https://huggingface.co/Qwen/Qwen3-VL-2B-Instruct), [GLM-OCR](https://huggingface.co/zai-org/GLM-OCR), MIT |
| Tìm theo ảnh trang | 11 | [colSmol-500M](https://huggingface.co/vidore/colSmol-500M), MIT | [colqwen2.5](https://huggingface.co/vidore/colqwen2.5-v0.2), MIT |

PP-OCRv6 nhận tiếng Việt theo bảng ngôn ngữ của `paddleocr` 3.7 trên máy, nhưng thẻ model không công bố điểm tiếng Việt. SenOCR-Vi
tự công bố 82,83 trên 160 trang tiếng Việt của MDPBench.

## Cẩn thận giấy phép

| Model | Vấn đề |
| --- | --- |
| `microsoft/layoutlmv3-base` | CC BY-NC-SA: không dùng thương mại |
| `vinai/phobert-base-v2` | AGPL-3.0, phải đồng ý điều khoản trước khi tải |
| `jinaai/jina-reranker-v3.5` | CC BY-NC |
| `nlpaueb/legal-bert-base-uncased` | CC BY-SA: bản fine-tune phải giữ cùng giấy phép |

Tải weights cần người duy trì đồng ý.
