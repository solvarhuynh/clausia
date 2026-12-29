# Lab 13. Tự train bộ não của trợ lý chat

**GUIDE:** chương 5 (LoRA, quantization) và mục 6.7 (chọn chức năng).

Trợ lý chat đã chạy. Mỗi tin nhắn được đổi thành một JSON gồm chức năng cần gọi và từ khóa, rồi backend thực hiện. Lab này thay
phần chọn chức năng bằng model bạn tự fine-tune.

```text
"Muốn nghỉ thì báo trước mấy ngày?"
→ {"action": "ask", "question": "Muốn nghỉ thì báo trước mấy ngày?", "keywords": "termination notice"}
```

Bạn **không** train từ con số 0: việc đó cần hàng tỷ token và rất nhiều GPU. Bạn dạy một model mở nhỏ làm đúng một việc hẹp.

## Viết `src/clausia/training/chat_data.py`

Tạo thêm `src/clausia/training/__init__.py`. `RouteRequest`, `Route` và `build_messages` nằm trong `clausia.assistant.router`.

```python
class Example(NamedTuple):
    group: str
    request: RouteRequest
    route: Route


def split_groups(examples: list[Example], validation: float = 0.2) -> tuple[list, list]: ...
def drop_leaks(
    examples: list[Example], test_messages: list[str], threshold: float = 0.8
) -> list: ...
def to_messages(example: Example) -> list[dict[str, str]]: ...
def mask_prompt(prompt_ids: list[int], full_ids: list[int]) -> list[int]: ...
```

- `split_groups`: các cách diễn đạt của cùng một yêu cầu luôn ở cùng một tập. Chia theo hash của tên nhóm, nên thêm dữ liệu mới
  không làm nhóm cũ đổi tập.
- `drop_leaks`: bỏ ví dụ giống câu trong tập test, đo bằng Jaccard trên tập từ (`tokenize` của BM25).
- `to_messages`: đúng những gì `build_messages` gửi lúc chạy, thêm một lượt `assistant` chứa JSON của `route`.
- `mask_prompt`: trả nhãn dài bằng `full_ids`, phần prompt là `-100` để loss chỉ tính trên câu trả lời. Prompt không phải phần đầu
  của `full_ids` thì ném `ValueError`; lỗi này thường do chat template.

## Thí nghiệm

[`examples/chat_routing.jsonl`](../../examples/chat_routing.jsonl) gồm 79 tin nhắn dùng để **chọn** model. Không train trên nó. Trước khi
bắt đầu, nhờ người khác viết ít nhất 100 tin nhắn làm tập **test** và cất đi tới bước cuối.

1. Chạy vòng 1 trong [models.md](../../docs/models.md): luật, model thế hệ trước và các model mới nhất.
2. Chọn model gốc để fine-tune: đọc accuracy, p50 và giá trị p. Nếu hai model không khác nhau rõ, lấy model nhỏ hơn. Ghi lý do loại từng
   model còn lại.
3. Viết khoảng 150 yêu cầu gốc, đủ 7 chức năng, tiếng Việt và tiếng Anh, có câu nói tiếp ý trước. Nhờ một model mở viết lại mỗi câu
   5–10 cách, rồi **tự đọc và sửa**. Dữ liệu sạch quan trọng hơn dữ liệu nhiều.
4. Fine-tune LoRA model đã chọn trên Modal. Điểm bắt đầu: r = 16, learning rate 2e-4, 3 epoch, dừng theo loss validation. Hỏi
   chi phí trước khi chạy.
5. Gộp adapter, đổi sang GGUF 4-bit, `ollama create clausia-router`, chạy lại vòng 1 có thêm `--model clausia-router`.
6. Train thêm một bản với 25% dữ liệu. Đường học cho biết nên viết thêm dữ liệu hay không.
7. Đo luật, model gốc và model đã train **một lần** trên tập test.

## Đạt khi

- `pytest labs/13_chat_router -q` xanh.
- `docs/results.md` có bảng: luật, model chưa train, model đã train, model đã train và nén. Mỗi dòng có accuracy, macro-F1, tỷ lệ từ
  khóa đúng và p50.
- Có kết luận: model tự train đáng dùng hay không. Nếu model 4B chưa train đã đủ tốt, lý do còn lại để train là tốc độ.

## Câu hỏi phỏng vấn

- Vì sao bộ chọn chức năng không được thấy nội dung hợp đồng?
- Vì sao phải che phần prompt khi tính loss?
- Chia ngẫu nhiên từng câu thay vì từng nhóm thì điểm validation sai theo hướng nào?
- JSON luôn đúng schema nhờ constrained decoding. Vậy fine-tune còn cải thiện được gì?
