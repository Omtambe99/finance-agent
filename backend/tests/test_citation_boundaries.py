from app.verification.parser import parse_citations
from eval.metrics import citation_recall


def test_trailing_markers_stay_with_the_preceding_claim() -> None:
    answer = "Sales rose 3.5%. [chunk:1] [chunk:2] Costs fell 2% [chunk:3]."
    assert [(c.label, c.claim_text) for c in parse_citations(answer)] == [
        (1, "Sales rose 3.5%."),
        (2, "Sales rose 3.5%."),
        (3, "Costs fell 2%."),
    ]


def test_trailing_marker_counts_toward_recall() -> None:
    assert citation_recall("Sales rose 3.5%. [chunk:1]", []) == 1.0


def test_markdown_lines_have_independent_coverage() -> None:
    answer = "- Sales rose 3% [chunk:1]\r\n- Costs fell 2%"
    assert citation_recall(answer, []) == 0.5


def test_marker_only_line_cannot_verify_an_unrelated_claim() -> None:
    answer = "Sales rose 3%.\n[chunk:1]"
    assert parse_citations(answer) == []
    assert citation_recall(answer, []) == 0.0


def test_numeric_sentence_start_does_not_extend_previous_claim() -> None:
    answer = "Revenue rose 5% [chunk:1]. 2025 guidance was unchanged."
    assert parse_citations(answer)[0].claim_text == "Revenue rose 5%."
    assert citation_recall(answer, []) == 0.5


def test_lowercase_sentence_start_preserves_recall_denominator() -> None:
    answer = "Sales rose 3%. iPhone revenue grew 4% [chunk:2]."
    assert citation_recall(answer, []) == 0.5
    assert parse_citations(answer)[0].claim_text == "iPhone revenue grew 4%."
