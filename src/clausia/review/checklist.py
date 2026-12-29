"""Danh sách điều khoản nên đọc kỹ, dò bằng mẫu câu chữ tiếng Anh và tiếng Việt.

Thấy mẫu nghĩa là hợp đồng có nhắc tới, chưa phải là điều khoản có lợi hay bất lợi. Không thấy
nghĩa là không có câu chữ khớp mẫu, chưa phải là hợp đồng thiếu điều khoản đó.
"""

import re
from typing import NamedTuple

from clausia.review.text import around
from clausia.types import CheckItem, Passage, SourcePage

MAX_MATCHES = 3


class Rule(NamedTuple):
    id: str
    label: str
    why: str
    pattern: re.Pattern[str]
    cuad: str | None
    """Loại điều khoản CUAD tương ứng, dùng để đo mẫu. None nghĩa là chưa đo được."""


def _rule(id: str, label: str, why: str, cuad: str | None, *patterns: str) -> Rule:
    # Văn bản PDF ngắt dòng ở bất kỳ đâu, nên mọi dấu cách trong mẫu khớp cả xuống dòng.
    source = "|".join(patterns).replace(" ", r"\s+")
    return Rule(id, label, why, re.compile(source, re.IGNORECASE), cuad)


RULES = (
    _rule(
        "termination",
        "Đơn phương chấm dứt",
        "Ai được dừng hợp đồng mà không cần lý do, và phải báo trước bao lâu?",
        "Termination For Convenience",
        r"\bterminat\w*\b[^.;]{0,160}\b(?:without cause|for convenience|for any reason|at any time"
        r"|sole discretion|with or without)\b",
        r"\bterminate (?:this|the) agreement\b[^.;]{0,80}\b(?:upon|on|by giving)\b[^.;]{0,80}"
        r"\bnotice\b",
        r"\bterminat\w* by (?:either|any) party\b",
        r"đơn phương chấm dứt",
        r"chấm dứt hợp đồng[^.;]{0,80}(?:bất kỳ lúc nào|báo trước)",
    ),
    _rule(
        "renewal",
        "Tự động gia hạn",
        "Hợp đồng có tự kéo dài không, và hạn chót để từ chối là khi nào?",
        "Renewal Term",
        r"\b(?:automatic(?:ally)?|successive|additional|subsequent)\b[^.;]{0,80}"
        r"\b(?:renew\w*|extend\w*)\b",
        r"\brenew(?:s|al|ed)?\b[^.;]{0,80}\b(?:terms?|periods?|years?)\b",
        r"(?:tự động|mặc nhiên) (?:được )?gia hạn",
        r"gia hạn hợp đồng",
    ),
    _rule(
        "liability_cap",
        "Giới hạn trách nhiệm",
        "Mức bồi thường tối đa là bao nhiêu, và có áp dụng cho cả hai bên không?",
        "Cap On Liability",
        r"\b(?:total|aggregate|maximum|cumulative|entire)\b[^.;]{0,40}\bliability\b",
        r"\bliab(?:le|ility)\b[^.;]{0,160}\b(?:exceed|consequential|incidental|indirect)\b",
        r"\blimitations? (?:of|on) liability\b",
        r"giới hạn trách nhiệm",
        r"(?:bồi thường|trách nhiệm)[^.;]{0,80}(?:tối đa|không vượt quá)",
    ),
    _rule(
        "penalty",
        "Phạt và bồi thường định trước",
        "Vi phạm thì trả bao nhiêu? Luật có thể giới hạn mức phạt, nên cần đối chiếu.",
        "Liquidated Damages",
        r"\bliquidated damages\b",
        r"\b(?:termination|cancellation) fees?\b",
        r"\bnot (?:as )?a penalty\b",
        r"phạt vi phạm",
        r"(?:tiền|mức|chịu) phạt",
    ),
    _rule(
        "exclusivity",
        "Độc quyền",
        "Bạn có bị cấm làm việc với bên khác không?",
        "Exclusivity",
        r"(?<!non-)(?<!non\s)\bexclusive(?:ly)?\b",
        r"\bexclusivity\b",
        r"độc quyền",
    ),
    _rule(
        "non_compete",
        "Không cạnh tranh",
        "Phạm vi, khu vực và thời gian bị hạn chế sau khi hợp đồng kết thúc.",
        "Non-Compete",
        r"\bnon-?compet\w*",
        r"\b(?:no|not|neither|nor|refrain)\b[^.;]{0,200}\bcompet(?:e|es|ing|itive|itor|itors)\b",
        r"không (?:được )?cạnh tranh",
        r"đối thủ cạnh tranh",
    ),
    _rule(
        "assignment",
        "Chuyển nhượng hợp đồng",
        "Bên kia có được chuyển hợp đồng cho người khác mà không hỏi bạn không?",
        "Anti-Assignment",
        r"\b(?:not|neither|no|nor|void)\b[^.;]{0,200}\b(?:assign(?:ed|s|ment|able)?)\b",
        r"\bassign\w*\b[^.;]{0,160}\b(?:consent|void)\b",
        r"chuyển (?:nhượng|giao)[^.;]{0,80}(?:hợp đồng|quyền|nghĩa vụ)",
    ),
    _rule(
        "ip",
        "Quyền sở hữu trí tuệ",
        "Sản phẩm bạn làm ra thuộc về ai, và từ thời điểm nào?",
        "Ip Ownership Assignment",
        r"\bwork(?:s)?[ -]made[ -]for[ -]hire\b",
        r"\bassigns?\b[^.;]{0,120}\bright, title\b",
        r"\b(?:sole|exclusive) (?:and exclusive )?property of\b",
        r"(?:quyền )?sở hữu trí tuệ",
    ),
    _rule(
        "audit",
        "Quyền kiểm tra sổ sách",
        "Bên kia được kiểm tra những gì, bao lâu một lần, ai trả chi phí?",
        "Audit Rights",
        r"\baudit(?:s|ed|ing|ors?)?\b",
        r"\binspect\w*\b[^.;]{0,80}\b(?:books|records)\b",
        r"kiểm toán",
        r"kiểm tra[^.;]{0,40}sổ sách",
    ),
    _rule(
        "insurance",
        "Bảo hiểm bắt buộc",
        "Bạn có phải mua bảo hiểm không, và mức bảo hiểm tối thiểu là bao nhiêu?",
        "Insurance",
        r"\binsurance\b",
        r"(?:mua|tham gia) bảo hiểm",
    ),
    _rule(
        "governing_law",
        "Luật áp dụng",
        "Tranh chấp xử theo luật nước nào?",
        "Governing Law",
        r"\bgovern(?:ed|ing)\b[^.;]{0,120}\blaws?\b",
        r"\blaws? of\b[^.;]{0,80}\b(?:shall |will )?govern",
        r"luật (?:áp dụng|điều chỉnh)",
        r"(?:điều chỉnh|giải thích)[^.;]{0,40}pháp luật",
    ),
    _rule(
        "dispute",
        "Giải quyết tranh chấp",
        "Ra tòa hay trọng tài, và ở đâu?",
        None,
        r"\barbitrat\w+",
        r"\b(?:exclusive )?jurisdiction\b",
        r"giải quyết tranh chấp",
        r"trọng tài",
        r"t(?:òa|oà) án",
    ),
    _rule(
        "confidentiality",
        "Bảo mật",
        "Thông tin nào phải giữ kín, và trong bao lâu?",
        None,
        r"\bconfidential(?:ity)?\b",
        r"\bnon-?disclosure\b",
        r"bảo mật",
        r"giữ bí mật",
    ),
    _rule(
        "late_payment",
        "Chậm thanh toán",
        "Hạn thanh toán và lãi chậm trả là bao nhiêu?",
        None,
        r"\b(?:late|overdue|past due|unpaid)\b[^.;]{0,120}\b(?:interest|fee|charge|per ?cent)",
        r"\binterest\b[^.;]{0,80}\b(?:late|overdue|past due|unpaid)\b",
        r"(?:chậm|trễ|quá hạn) (?:thanh toán|trả)",
        r"lãi (?:suất )?(?:chậm trả|quá hạn)",
    ),
)


def review(pages: list[SourcePage]) -> list[CheckItem]:
    return [
        CheckItem(id=rule.id, label=rule.label, why=rule.why, matches=find(rule, pages))
        for rule in RULES
    ]


def find(rule: Rule, pages: list[SourcePage], limit: int | None = MAX_MATCHES) -> list[Passage]:
    found: list[Passage] = []
    for page in pages:
        covered = 0
        for match in rule.pattern.finditer(page.text):
            if match.start() < covered:
                continue
            passage = around(page, *match.span())
            covered = passage.end
            found.append(passage)
            if len(found) == limit:
                return found
    return found
