"""So hai phiên bản của cùng một hợp đồng theo từng câu."""

import re
from difflib import SequenceMatcher
from itertools import zip_longest

from clausia.review.text import sentences
from clausia.types import Change, Passage, SourcePage

SAME_SENTENCE = 0.5


def compare(before: list[SourcePage], after: list[SourcePage]) -> list[Change]:
    """Chỉ bỏ qua khác biệt về khoảng trắng; đổi hoa thường hay một con số đều được báo.

    Câu bị dời chỗ hiện thành một lần xóa và một lần thêm.
    """
    old = [s for page in before for s in sentences(page)]
    new = [s for page in after for s in sentences(page)]
    matcher = SequenceMatcher(None, [_key(s) for s in old], [_key(s) for s in new], autojunk=False)
    changes = []
    for tag, a, b, c, d in matcher.get_opcodes():
        if tag == "equal":
            continue
        for left, right in zip_longest(old[a:b], new[c:d]):
            if left and right and _similarity(left, right) >= SAME_SENTENCE:
                changes.append(Change(kind="changed", before=left, after=right))
                continue
            if left:
                changes.append(Change(kind="removed", before=left))
            if right:
                changes.append(Change(kind="added", after=right))
    return changes


def _key(sentence: Passage) -> str:
    return re.sub(r"\s+", " ", sentence.text)


def _similarity(a: Passage, b: Passage) -> float:
    return SequenceMatcher(None, a.text.split(), b.text.split(), autojunk=False).ratio()
