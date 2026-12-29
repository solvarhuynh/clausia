"""So hai phiên bản của cùng một hợp đồng theo từng câu."""

import re
from collections.abc import Iterator
from difflib import SequenceMatcher
from itertools import zip_longest

from clausia.review.text import sentences
from clausia.types import Change, Passage, SourcePage

SAME_SENTENCE = 0.5
# Vùng khác nhau lớn hơn mức này thì ghép câu theo thứ tự, để thời gian không tăng theo bình phương.
MAX_PAIRS = 2_500
# Tương tự với hai câu quá dài, thường là văn bản không có dấu chấm.
MAX_WORD_PAIRS = 1_000_000

Pair = tuple[Passage | None, Passage | None]


def compare(before: list[SourcePage], after: list[SourcePage]) -> list[Change]:
    """Chỉ bỏ qua khác biệt về khoảng trắng; đổi hoa thường hay một con số đều được báo.

    Câu bị dời chỗ hiện thành một lần xóa và một lần thêm.
    """
    old, new = _sentences(before), _sentences(after)
    matcher = SequenceMatcher(None, [_key(s) for s in old], [_key(s) for s in new], autojunk=False)
    changes = []
    for tag, a, b, c, d in matcher.get_opcodes():
        if tag == "equal":
            continue
        for left, right in _align(old[a:b], new[c:d]):
            if left and right:
                changes.append(Change(kind="changed", before=left, after=right))
            elif left:
                changes.append(Change(kind="removed", before=left))
            else:
                changes.append(Change(kind="added", after=right))
    return changes


def _sentences(pages: list[SourcePage]) -> list[Passage]:
    # Mục lục viết ". . . . ." tạo ra hàng nghìn "câu" chỉ có một dấu chấm.
    return [s for page in pages for s in sentences(page) if re.search(r"\w", s.text)]


def _key(sentence: Passage) -> str:
    return re.sub(r"\s+", " ", sentence.text)


def _align(old: list[Passage], new: list[Passage]) -> Iterator[Pair]:
    """Ghép mỗi câu cũ với bản sửa của nó, giữ thứ tự và có tổng độ giống lớn nhất.

    Ghép theo vị trí thì chỉ một câu chèn ở đầu cũng làm lệch mọi cặp phía sau.
    """
    if len(old) * len(new) > MAX_PAIRS:
        for left, right in zip_longest(old, new):
            if left and right and _similarity(left, right) >= SAME_SENTENCE:
                yield left, right
                continue
            if left:
                yield left, None
            if right:
                yield None, right
        return

    scores = [[_similarity(left, right) for right in new] for left in old]
    # best[i][j]: tổng độ giống lớn nhất khi ghép old[i:] với new[j:].
    best = [[0.0] * (len(new) + 1) for _ in range(len(old) + 1)]
    for i in reversed(range(len(old))):
        for j in reversed(range(len(new))):
            best[i][j] = max(best[i + 1][j], best[i][j + 1])
            if scores[i][j] >= SAME_SENTENCE:
                best[i][j] = max(best[i][j], scores[i][j] + best[i + 1][j + 1])
    i = j = 0
    while i < len(old) and j < len(new):
        paired = scores[i][j] >= SAME_SENTENCE
        if paired and best[i][j] == scores[i][j] + best[i + 1][j + 1]:
            yield old[i], new[j]
            i, j = i + 1, j + 1
        elif best[i][j] == best[i + 1][j]:
            yield old[i], None
            i += 1
        else:
            yield None, new[j]
            j += 1
    yield from ((left, None) for left in old[i:])
    yield from ((None, right) for right in new[j:])


def _similarity(a: Passage, b: Passage) -> float:
    """Tỷ lệ từ chung theo thứ tự. Trả 0 ngay khi cận trên cho thấy hai câu không đủ giống."""
    left, right = a.text.split(), b.text.split()
    matcher = SequenceMatcher(None, left, right, autojunk=False)
    if matcher.real_quick_ratio() < SAME_SENTENCE:
        return 0.0
    upper = matcher.quick_ratio()
    if upper < SAME_SENTENCE:
        return 0.0
    # Hai câu quá dài thì chấp nhận cận trên, không so thứ tự từ.
    return upper if len(left) * len(right) > MAX_WORD_PAIRS else matcher.ratio()
