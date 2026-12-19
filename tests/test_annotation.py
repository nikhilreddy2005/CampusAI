import importlib.util
from pathlib import Path
from types import SimpleNamespace

ROOT=Path(__file__).resolve().parents[1]
def load(name):
    spec=importlib.util.spec_from_file_location(name,ROOT/"scripts"/(name+".py"))
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def test_draft_not_promoted():
    m=load("annotate_questions")
    r=SimpleNamespace(search=lambda *a,**k:[])
    row={"id":"one","question":"What do the applicable B.Tech 2019 scheme documents specify about attendance?","scheme":"2019"}
    out=m.annotate([row],r)[0]
    assert out["gold_answer"] is None and out["expected_evidence"] is None
    assert out["status"]=="no-candidate-evidence"

def test_silver_from_actual_span():
    m=load("build_silver_benchmark")
    doc=SimpleNamespace(id="doc",key="doc@v1",scheme="2019",version="v1",status="research")
    c=SimpleNamespace(document=doc,page=2,ordinal=0,id="c",text="The normal duration of the programme is 4 academic years for all students.")
    rows=m.build([c])
    assert len(rows)==1 and rows[0]["answer_contains"]==["4 academic years"]
    assert "[BLANK]" in rows[0]["request"]["question"]
    assert "4 academic years" not in rows[0]["request"]["question"]

def test_review_needs_explicit_attestation_and_reason():
    import pytest
    m = load("validate_reviews")
    drafts = [{"id":"q","scheme":"2019","question":"Which student is the class representative?"}]
    record = dict(id="q", decision="unanswerable", reviewer="reader",
                  independent_review_attested=True, reason="No class list in snapshot.")
    for change in ({"independent_review_attested":"false"}, {"reviewer":None}, {"reason":None}):
        with pytest.raises(ValueError):
            m.validate(drafts, [record | change], [])
    assert m.validate(drafts, [record], [])["remaining"] == 0
