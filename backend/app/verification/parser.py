"""Extract [chunk:N] citation markers and their containing claim sentences."""

from __future__ import annotations

import re
from dataclasses import dataclass

# Citation marker, e.g. "[chunk:3]".
_MARKER_RE = re.compile(r"\[chunk:(\d+)\]")

# Bind same-line citations after punctuation before splitting claims.
_TRAILING_MARKERS_RE = re.compile(r"([.!?])((?:[ \t]*\[chunk:\d+\])+)")
_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+|[\r\n]+")

_WHITESPACE_RE = re.compile(r"\s+")
_SPACE_BEFORE_PUNCT_RE = re.compile(r"\s+([.,;:!?])")


@dataclass(slots=True)
class ParsedCitation:
    marker: str        # e.g. "chunk:3"
    label: int
    claim_text: str    # containing sentence, markers stripped


def split_claims(answer: str) -> list[str]:
    """Keep trailing source markers with their sentence, never across lines."""
    normalized = _TRAILING_MARKERS_RE.sub(r"\2\1", answer)
    parts = _SENTENCE_SPLIT_RE.split(normalized)
    return [stripped for part in parts if (stripped := part.strip())]


def _clean_claim(sentence: str) -> str:
    """Strip all citation markers and normalize whitespace in a sentence."""
    claim = _MARKER_RE.sub(" ", sentence)
    claim = _WHITESPACE_RE.sub(" ", claim).strip()
    return _SPACE_BEFORE_PUNCT_RE.sub(r"\1", claim)


def parse_citations(answer: str) -> list[ParsedCitation]:
    """Return one ParsedCitation per [chunk:N] marker occurrence, in document order.

    The claim text is the sentence containing the marker, with every marker
    removed and whitespace collapsed. A sentence carrying multiple markers
    (e.g. "... [chunk:1][chunk:2].") yields one entry per marker, all sharing
    the same claim text.
    """
    citations: list[ParsedCitation] = []
    for sentence in split_claims(answer):
        matches = list(_MARKER_RE.finditer(sentence))
        if not matches:
            continue
        claim_text = _clean_claim(sentence)
        if not any(char.isalnum() for char in claim_text):
            continue
        for match in matches:
            label = int(match.group(1))
            citations.append(
                ParsedCitation(marker=f"chunk:{label}", label=label, claim_text=claim_text)
            )
    return citations
