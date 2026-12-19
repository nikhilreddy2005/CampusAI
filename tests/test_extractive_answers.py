from pathlib import Path

import pytest

from campusai.baseline import ExtractiveGenerator, LexicalRetriever
from campusai.catalog import applicable, ingest, load_chunks
from campusai.generation import evidence_options
from campusai.models import Ask
from campusai.service import Service


CASES = [
    ("How much is the course registration fee?", None),
    ("How many marks are awarded for the laboratory report?", None),
    ("What font size must be used in the laboratory report?", None),
    ("Whose approval is needed for course registration?", "adviser approval"),
    ("When must the laboratory report be submitted?", "seven days"),
    ("Who reviews late course registration requests?", "academic office"),
]


@pytest.mark.parametrize("question,expected", CASES)
def test_ollama_candidates(tmp_path, question, expected):
    db = tmp_path / "demo.sqlite3"
    ingest(Path(__file__).resolve().parents[1] / "data/demo/manifest.json", db)
    request = Ask(question=question, scheme="2024", semester=3,
                  as_of="2026-12-17", mode="demo")
    options = evidence_options(request, [c for c in load_chunks(db) if applicable(c.document, request)])
    if expected is None:
        assert not options
    else:
        assert any(expected in sentence.lower() for sentence, _ in options)


@pytest.mark.parametrize("question,expected", CASES)
def test_extractive_answers(tmp_path, question, expected):
    db = tmp_path / "demo.sqlite3"
    ingest(Path(__file__).resolve().parents[1] / "data/demo/manifest.json", db)
    service = Service(LexicalRetriever(db), ExtractiveGenerator(), engine="extractive")
    request = Ask(question=question, scheme="2024", semester=3,
                  as_of="2026-12-17", mode="demo")
    answer = service.ask(request)
    assert answer.retrieved
    if expected is None:
        assert answer.status == "abstained" and not answer.claims
    else:
        assert answer.status == "answered"
        assert expected in answer.claims[0].text.lower()
        assert answer.claims[0].text == answer.claims[0].citation.quote
