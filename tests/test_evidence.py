import json
from pathlib import Path
from campusai.catalog import ingest,load_chunks,applicable
from campusai.models import Ask
from campusai.generation import evidence_options,select_evidence,LocalGenerator

ROOT=Path(__file__).resolve().parents[1]

def fixture(tmp_path):
    db=tmp_path/"catalog.sqlite3"
    ingest(ROOT/"data/starter-manifest.json",db)
    return load_chunks(db)

def test_llm_cannot_add_unsupported_text(tmp_path,monkeypatch):
    from campusai import generation
    chunks=fixture(tmp_path)
    req=Ask(question="When does the simulated course registration window close?",scheme="2024",mode="demo",as_of="2026-12-17")
    scoped=[c for c in chunks if applicable(c.document,req)]
    opts=evidence_options(req,scoped)
    assert opts and "15 January 2027" in opts[0][0]
    monkeypatch.setattr(generation,"ollama",lambda messages, **kwargs:'{"evidence_ids":[1],"text":"invented date"}')
    claims=LocalGenerator().answer(req,scoped)
    assert claims[0].text==claims[0].citation.quote and "15 January 2027" in claims[0].text
    for bad in ('{"evidence_ids":[0]}','{"evidence_ids":[true]}','{"evidence_ids":[999]}','{"evidence_ids":"1"}'):
        assert select_evidence(bad,opts)==[]

def test_reject_wrong_topic(tmp_path):
    chunks=fixture(tmp_path)
    req=Ask(question="What is the university scholarship amount for international students?",scheme="2024",mode="demo",as_of="2026-12-17")
    assert not evidence_options(req,[c for c in chunks if applicable(c.document,req)])

def test_reference_scope(tmp_path):
    chunks=fixture(tmp_path)
    req=Ask(question="Where is my student profile?",scheme="2024",mode="reference",as_of="2026-12-17")
    assert {c.document.id for c in chunks if applicable(c.document,req)}=={"student-faq","portal-guide"}
    assert not any(applicable(c.document,req.model_copy(update={"mode":"verified"})) for c in chunks)
    older=Ask(question=req.question,scheme="2024",mode="reference",as_of="2025-12-17")
    assert not any(applicable(c.document,older) for c in chunks)
