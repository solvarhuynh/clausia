import json
import unicodedata
from io import BytesIO

import pytest
from fastapi.testclient import TestClient
from pypdf import PageObject, PdfWriter
from pypdf.generic import (
    DecodedStreamObject,
    DictionaryObject,
    NameObject,
)

from clausia.api import _load, app
from clausia.evaluation.run import evaluate


@pytest.fixture(autouse=True)
def forget_contracts():
    """API nhớ hợp đồng theo nội dung, nên kết quả của test này có thể lọt sang test khác."""
    _load.cache_clear()


def make_pdf(with_clause):
    writer = PdfWriter()
    writer.add_blank_page(width=300, height=200)
    if with_clause:
        page = writer.add_blank_page(width=300, height=200)
        font = DictionaryObject(
            {
                NameObject("/Type"): NameObject("/Font"),
                NameObject("/Subtype"): NameObject("/Type1"),
                NameObject("/BaseFont"): NameObject("/Helvetica"),
            }
        )
        page[NameObject("/Resources")] = DictionaryObject(
            {
                NameObject("/Font"): DictionaryObject({NameObject("/F1"): font}),
            }
        )
        stream = DecodedStreamObject()
        stream.set_data(b"BT /F1 12 Tf 20 100 Td (Governing law.) Tj ET")
        page.replace_contents(stream)
    output = BytesIO()
    writer.write(output)
    return output.getvalue()


def post_search(filename, data, query):
    with TestClient(app) as client:
        return client.post(
            "/contracts/search", files={"file": (filename, data)}, data={"query": query}
        )


def test_pdf_match_points_to_original_page_after_blank_page():
    response = post_search("agreement.pdf", make_pdf(True), "governing law")
    assert response.status_code == 200
    assert response.json() == {
        "pdf_pages": 2,
        "pages_without_text": [1],
        "matches": [{"text": "Governing law.", "page_number": 2, "start": 0, "end": 14}],
    }


def test_text_match_preserves_unicode_offsets_and_punctuation():
    source = "Parties \U0001f4c4\r\n\r\n  R\u00e9siliation: trente jours.  "
    result = post_search("agreement.txt", source.encode(), "R\u00c9SILIATION")
    assert result.status_code == 200
    body = result.json()
    (hit,) = body["matches"]
    assert hit["page_number"] is None and body["pdf_pages"] is None
    assert source[hit["start"] : hit["end"]] == hit["text"] == "R\u00e9siliation: trente jours."


@pytest.mark.parametrize(
    ("name", "data", "status"),
    [
        ("scan.pdf", make_pdf(False), 422),
        ("agreement.pdf", b"not a PDF", 422),
        ("agreement.docx", b"document", 415),
    ],
)
def test_rejects_unreadable_documents(name, data, status):
    assert post_search(name, data, "law").status_code == status


def test_absent_terms_return_empty_matches():
    response = post_search("agreement.txt", b"Governing law.", "arbitration")
    assert response.status_code == 200
    assert response.json()["matches"] == []


def test_evaluation_counts_hits_misses_and_false_positives(tmp_path):
    (tmp_path / "terms.txt").write_text("Governing law.", encoding="utf-8")
    span = {"page_number": None, "start": 0, "text": "Governing law."}
    cases = [
        {"case_id": key, "document": "terms.txt", "query": query, "evidence": evidence}
        for key, query, evidence in (
            ("hit", "law", [span]),
            ("miss", "jurisdiction", [span]),
            ("false_positive", "law of assignment", []),
            ("no_match", "arbitration", []),
        )
    ]
    manifest = tmp_path / "cases.jsonl"
    manifest.write_text("\n".join(map(json.dumps, cases)), encoding="utf-8")
    report = evaluate(manifest, 5)
    assert report["answerable"] == report["unanswerable"] == 2
    assert report["hit_rate_at_k"] == report["mrr_at_k"] == 0.5
    assert report["unanswerable_with_results"] == 1
    assert [row["first_relevant_rank"] for row in report["cases"]] == [1, None, None, None]

    span["start"] = 1
    manifest.write_text(json.dumps(cases[0]), encoding="utf-8")
    with pytest.raises(ValueError, match="hit:"):
        evaluate(manifest, 5)


def test_half_a_surrogate_pair_does_not_break_the_response(monkeypatch):
    monkeypatch.setattr(PageObject, "extract_text", lambda page: "Governing law \ud835 x")
    response = post_search("agreement.pdf", make_pdf(True), "law")
    assert response.status_code == 200
    assert response.json()["matches"][0]["text"] == "Governing law \ufffd x"


@pytest.mark.parametrize("error", [AttributeError, RecursionError, NotImplementedError])
def test_any_parser_failure_is_reported_as_unreadable(monkeypatch, error):
    def fail(page):
        raise error("nội dung bí mật")

    monkeypatch.setattr(PageObject, "extract_text", fail)
    response = post_search("agreement.pdf", make_pdf(True), "law")
    assert response.status_code == 422 and "bí mật" not in response.text


@pytest.mark.parametrize(("password", "status"), [("", 200), ("secret", 422)])
def test_only_pdfs_that_ask_for_a_password_are_locked(password, status):
    writer = PdfWriter(clone_from=BytesIO(make_pdf(True)))
    writer.encrypt(password, "owner", algorithm="RC4-128")
    output = BytesIO()
    writer.write(output)
    assert post_search("agreement.pdf", output.getvalue(), "law").status_code == status


def test_decomposed_query_matches():
    query = unicodedata.normalize("NFD", "chấm dứt")
    assert post_search("c.txt", "Chấm dứt hợp đồng.".encode(), query).json()["matches"]


@pytest.mark.parametrize(
    ("query", "detail"),
    [
        ("bí mật " * 50, "Từ khóa dài quá 200 ký tự."),
        ("", "Từ khóa đang trống."),
        ("?!", "Hãy nhập nội dung có chữ hoặc số."),
    ],
)
def test_invalid_input_gets_a_readable_message_without_echo(query, detail):
    response = post_search("c.txt", b"Governing law.", query)
    assert response.status_code == 422
    assert response.json() == {"detail": detail}


def test_compare_reports_pages_it_could_not_read():
    with TestClient(app) as client:
        body = client.post(
            "/contracts/compare",
            files={"file": ("a.txt", b"Governing law."), "previous": ("b.pdf", make_pdf(True))},
        ).json()
    assert body == {
        "changes": [],
        "pdf_pages": None,
        "pages_without_text": [],
        "previous_pages_without_text": [1],
    }
