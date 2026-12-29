import json
from io import BytesIO

import pytest
from fastapi.testclient import TestClient
from pypdf import PdfWriter
from pypdf.generic import (
    DecodedStreamObject,
    DictionaryObject,
    NameObject,
)

from clausia.api import app
from clausia.evaluation.run import evaluate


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
