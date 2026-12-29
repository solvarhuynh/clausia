import random
import unicodedata

import cv2
import numpy as np
import pytest

from clausia.evaluation.ocr import cer, number_recall, wer
from clausia.ingest.chunking import split_passages
from clausia.retrieval.bm25 import BM25Index
from clausia.vision.ocr import OcrLine, page_from_lines, read_scan
from clausia.vision.preprocess import binarize, denoise, deskew


def printed_page() -> np.ndarray:
    """Trang trắng 1000x800 có chữ đen, lề phải so le."""
    page = np.full((1000, 800), 255, np.uint8)
    for i in range(16):
        words = "Either party may terminate this agreement"[: 22 + (i * 7) % 19]
        cv2.putText(page, words, (90, 150 + i * 46), cv2.FONT_HERSHEY_SIMPLEX, 0.85, 0, 2)
    return page


def rotation(angle: float) -> np.ndarray:
    return cv2.getRotationMatrix2D((400, 500), angle, 1.0)


def warp(image: np.ndarray, matrix: np.ndarray) -> np.ndarray:
    return cv2.warpAffine(image, matrix, (800, 1000), borderValue=255)


def overlap(a: np.ndarray, b: np.ndarray) -> float:
    dark_a, dark_b = a < 128, b < 128
    return (dark_a & dark_b).sum() / max((dark_a | dark_b).sum(), 1)


# Đo lỗi


def test_cer_and_wer_match_hand_calculation():
    assert cer(["30 days"], ["3O day"]) == pytest.approx(2 / 7)
    assert wer(["30 days"], ["3O day"]) == 1.0
    assert wer(["trong vòng 30 ngày"], ["trong 30 ngày"]) == pytest.approx(1 / 4)
    assert cer(["abc"], [""]) == 1.0
    assert cer(["ab"], ["abxyz"]) == 1.5


def test_long_pages_weigh_more_than_short_ones():
    assert cer(["a" * 98, "bb"], ["a" * 98, "xx"]) == pytest.approx(0.02)


def test_accents_and_line_breaks_do_not_count_as_errors():
    text = "Chấm dứt hợp đồng"
    assert cer([text], [unicodedata.normalize("NFD", "  Chấm dứt\nhợp   đồng ")]) == 0
    assert cer(["phạt"], ["phat"]) == pytest.approx(1 / 4)


def test_pages_must_be_paired_and_have_reference_text():
    with pytest.raises(ValueError):
        cer(["a", "b"], ["a"])
    with pytest.raises(ValueError):
        wer(["  "], ["a"])


def test_number_recall_counts_whole_numbers():
    reference = "Phạt 8% của 5.000.000 đồng trong 30 ngày, kể từ 01/05/2026"
    assert number_recall([reference], [reference]) == 1.0
    assert number_recall([reference], [reference.replace("5.000.000", "5.000.00")]) == 0.75
    assert number_recall(["30 hoặc 30"], ["30 hoặc 3O"]) == 0.5
    assert number_recall(["trang 1", "trang 2"], ["trang 2", "trang 1"]) == 0.0
    assert number_recall(["không có số"], ["12"]) is None


# Xử lý ảnh


def test_denoise_removes_specks_but_keeps_accents():
    page = printed_page()
    page[40:45, 40:45] = 0  # cỡ một dấu nặng khi quét 300 DPI
    clean = page.copy()
    rng = np.random.default_rng(0)
    specks = [(y, x) for y in range(60, 100, 5) for x in range(20, 780, 9)]
    for y, x in specks:
        page[y, x] = rng.integers(0, 60)
    result = denoise(page)
    assert result.shape == page.shape and result.dtype == np.uint8
    assert min(result[y, x] for y, x in specks) > 200
    assert result[42, 42] < 60
    assert overlap(result, clean) > 0.75


def test_binarize_survives_uneven_light():
    page = printed_page()
    light = np.linspace(1.0, 0.35, 800)
    faded = np.where(page < 128, 100, 255)
    photo = (faded * light).astype(np.uint8)
    before = photo.copy()
    result = binarize(photo)
    assert set(np.unique(result)) <= {0, 255}
    assert overlap(result, page) > 0.75
    np.testing.assert_array_equal(photo, before)


@pytest.mark.parametrize("angle", [-7, -1.5, 0, 2, 6])
def test_deskew_levels_the_lines_and_returns_its_matrix(angle):
    page = printed_page()
    skewed = warp(page, rotation(angle))
    result, matrix = deskew(skewed)
    assert result.shape == skewed.shape and matrix.shape == (2, 3)
    total = matrix @ np.vstack([rotation(angle), [0, 0, 1]])
    assert abs(np.degrees(np.arctan2(total[1, 0], total[0, 0]))) < 0.3
    assert overlap(result, warp(page, total)) > 0.6
    assert result[2:8, 2:8].min() > 200 and result[-8:-2, -8:-2].min() > 200


def test_blank_page_is_left_alone():
    blank = np.full((1000, 800), 255, np.uint8)
    result, matrix = deskew(blank)
    np.testing.assert_array_equal(result, blank)
    np.testing.assert_allclose(matrix, [[1, 0, 0], [0, 1, 0]])


# Từ dòng chữ thành trang


def line(text: str, top: float, left: float = 0.1, right: float = 0.9) -> OcrLine:
    return OcrLine(text, (left, top, right, top + 0.02))


CONTRACT = [
    line("Điều 7. Thanh toán", 0.100),
    line("Bên A thanh toán trong 30 ngày", 0.125),
    line("kể từ ngày nhận hóa đơn.", 0.150),
    line("Điều 8.", 0.200, right=0.2),
    line("Chấm dứt", 0.204, left=0.22),
    line("Mỗi bên phải báo trước 45 ngày.", 0.225),
]
TEXT = (
    "Điều 7. Thanh toán\nBên A thanh toán trong 30 ngày\nkể từ ngày nhận hóa đơn.\n\n"
    "Điều 8. Chấm dứt\nMỗi bên phải báo trước 45 ngày."
)


def test_lines_become_rows_and_paragraphs_in_any_input_order():
    lines = CONTRACT.copy()
    for seed in range(5):
        random.Random(seed).shuffle(lines)
        page = page_from_lines(lines, 3)
        assert (page.text, page.number) == (TEXT, 3)


def test_text_is_nfc_and_empty_lines_are_dropped():
    lines = [line("  ", 0.1), line(unicodedata.normalize("NFD", " Điều khoản "), 0.2)]
    assert page_from_lines(lines, 1).text == "Điều khoản"
    assert page_from_lines([], 2).text == ""


class FakeEngine:
    """Trả sẵn các dòng theo độ sáng của ảnh nhận được."""

    def __init__(self, by_brightness: dict[int, list[OcrLine]]):
        self.by_brightness = by_brightness

    def read(self, image: np.ndarray) -> list[OcrLine]:
        return self.by_brightness[int(image[0, 0])]


def test_scan_can_be_searched_with_the_right_page_number():
    images = [np.full((10, 10), value, np.uint8) for value in (1, 2, 3)]
    engine = FakeEngine({1: [line("Hợp đồng dịch vụ", 0.1)], 2: [], 3: CONTRACT})
    pages = read_scan(images, engine)
    assert [p.number for p in pages] == [1, 2, 3]
    assert pages[1].text == ""
    match = BM25Index(split_passages(pages)).search("chấm dứt", 1)[0]
    assert match.page_number == 3
    assert match.text == TEXT.split("\n\n")[1] == pages[2].text[match.start : match.end]


def test_preprocessing_can_be_switched_on():
    images = [np.full((10, 10), 1, np.uint8)]
    engine = FakeEngine({1: [], 9: [line("Đã xử lý", 0.1)]})
    assert read_scan(images, engine)[0].text == ""
    assert read_scan(images, engine, preprocess=lambda image: image * 9)[0].text == "Đã xử lý"
