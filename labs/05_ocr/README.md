# Lab 5. Xử lý ảnh và OCR

**GUIDE:** mục 4.1, 4.2 và 4.4.

Clausia chỉ đọc được PDF có lớp chữ. Hợp đồng đã ký thường là bản scan hoặc ảnh chụp, nên giao diện đang báo trang trống. Lab này biến
ảnh thành `SourcePage`; tìm kiếm, hỏi đáp và rà soát dùng lại được ngay mà không phải sửa.

```powershell
.\.venv\Scripts\python -m pip install -e ".[api,dev,cv]"
.\.venv\Scripts\python -m pytest labs/05_ocr -q
```

Test tự vẽ ảnh và dùng engine giả, nên chưa cần tải model.

## Viết `src/clausia/evaluation/ocr.py`

```python
def cer(references: list[str], hypotheses: list[str]) -> float: ...
def wer(references: list[str], hypotheses: list[str]) -> float: ...
def number_recall(references: list[str], hypotheses: list[str]) -> float | None: ...
```

- Mỗi phần tử là một trang. Đưa cả hai về Unicode NFC và gộp khoảng trắng trước khi so.
- `cer` và `wer` lấy tổng số lỗi chia tổng độ dài bản đúng của mọi trang, không lấy trung bình từng trang. Số trang lệch nhau hoặc bản
  đúng trống thì ném `ValueError`.
- `number_recall` là tỷ lệ số trong bản đúng được đọc đúng, tính theo từng trang. Một số là chuỗi chữ số, có thể có `.`, `,` hoặc `/` ở
  giữa, như `30`, `5.000.000`, `01/05/2026`. Không có số nào thì trả `None`.

## Viết `src/clausia/vision/preprocess.py`

Tạo thêm `src/clausia/vision/__init__.py`. Ảnh vào là ảnh xám `uint8`, chữ tối trên nền sáng. Không sửa ảnh gốc.

```python
def denoise(image: np.ndarray) -> np.ndarray: ...
def binarize(image: np.ndarray) -> np.ndarray: ...
def deskew(image: np.ndarray) -> tuple[np.ndarray, np.ndarray]: ...
```

- `denoise` xóa đốm một điểm ảnh nhưng giữ dấu nặng.
- `binarize` trả ảnh chỉ có 0 và 255, và vẫn đúng khi một bên trang bị tối.
- `deskew` xử lý góc nghiêng trong ±10°, còn lệch dưới 0,3°. Nó giữ kích thước ảnh, tô trắng phần hở, và trả thêm ma trận affine 2×3 đi
  từ ảnh gốc sang ảnh đã xoay. Lab 6 dùng ma trận này để tô đúng chỗ trên trang gốc.

## Viết `src/clausia/vision/ocr.py`

```python
@dataclass(frozen=True)
class OcrLine:
    text: str
    box: tuple[float, float, float, float]  # trái, trên, phải, dưới; tỷ lệ 0–1 theo trang
    confidence: float | None = None  # chỉ khi engine cung cấp


class OcrEngine(Protocol):
    def read(self, image: np.ndarray) -> list[OcrLine]: ...


def page_from_lines(lines: list[OcrLine], number: int) -> SourcePage: ...
def read_scan(
    images: list[np.ndarray],
    engine: OcrEngine,
    preprocess: Callable[[np.ndarray], np.ndarray] = lambda image: image,
) -> list[SourcePage]: ...
```

- `page_from_lines` sắp dòng từ trên xuống. Các hộp cùng hàng nối bằng dấu cách, từ trái sang phải. Khoảng hở lớn giữa hai hàng thành
  một dòng trống, vì `split_passages` dựa vào dòng trống để tách đoạn. Văn bản ở dạng NFC. Trang hai cột để lại cho lab 6.
- `read_scan` đánh số trang từ 1 và giữ cả trang trống, để số trang luôn khớp với tệp gốc.

## Nối PaddleOCR

Viết `PaddleEngine` trong `src/clausia/vision/paddle.py`; phần này không có test vì cần weights. Lần chạy đầu tải khoảng 0,14 GB.

```python
PaddleOCR(
    lang="vi",
    use_doc_orientation_classify=False,
    use_doc_unwarping=False,
    use_textline_orientation=False,
)
```

Tắt ba bước có sẵn để đo đúng phần xử lý ảnh của bạn. `predict(image)` nhận ảnh BGR và trả một kết quả cho mỗi ảnh, gồm `rec_texts`,
`rec_scores` và `rec_boxes` tính theo điểm ảnh. Import `paddleocr` bên trong class để phần còn lại chạy được khi chưa cài.

## Thí nghiệm

Hai bộ trang, chia theo **hợp đồng** thành validation và test:

- **Trang tạo từ CUAD.** Lấy 20 trang từ các hợp đồng validation của `cuad.assign_splits`, vẽ bằng `pypdfium2` ở 150 và 300 DPI, rồi
  thêm nghiêng 2°, mờ, nhiễu, sáng lệch. Dùng lớp chữ của PDF làm bản đúng, sau khi tự đọc lại cả 20 trang.
- **Trang tiếng Việt thật.** In hợp đồng mẫu rồi scan và chụp điện thoại, khoảng 50 trang. Văn bản đem in là bản đúng. Để riêng 20 trang
  làm test.

1. Đo CER, WER và `number_recall` khi không xử lý ảnh. Đây là baseline.
2. Bật từng bước một, rồi bật tất cả. Ghi cả bước làm kết quả **kém đi**.
3. Đọc 30 lỗi và gắn nhãn: dấu thanh, chữ và số lẫn nhau, mất dòng, sai thứ tự, lỗi khác.
4. Đo ảnh hưởng tới tìm kiếm trên cùng các hợp đồng. Một đoạn trong top 5 tính là đúng khi chứa ít nhất 80% số từ của đáp án; áp dụng cùng
   cách tính cho lớp chữ gốc và text OCR.
5. Ghi thời gian mỗi trang trên CPU. Lab 16 cần con số này.

## Đạt khi

- `pytest labs/05_ocr -q` xanh.
- `docs/results.md` có bảng bật/tắt từng bước với CER, WER, `number_recall` và giây mỗi trang, tách riêng hai bộ trang.
- Biết Hit@5 giảm bao nhiêu khi đọc bằng OCR, và chọn được một cấu hình kèm lý do.
- API đọc được trang scan: trang có lớp chữ vẫn đi đường cũ, chỉ trang trống mới qua OCR.

## Câu hỏi phỏng vấn

- OCR đúng 98% ký tự. Vì sao vẫn có thể chưa dùng được cho hợp đồng?
- Vì sao xử lý ảnh mạnh tay có thể làm model OCR hiện đại đọc kém đi?
- Otsu hỏng trong trường hợp nào, và adaptive threshold phải trả giá gì?
- Vì sao cộng lỗi trên mọi trang rồi mới chia, thay vì lấy trung bình CER từng trang?
