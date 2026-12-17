from campusai.models import Ask,Chunk,Document
from campusai.generation import evidence_options,LocalGenerator
from campusai.service import grounded_claims

def fixture():
    doc=Document(id="fixture",version="v1",title="Fictional regression fixture",path="f.txt",source_url="https://gecskp.ac.in/f.pdf",status="research",scheme="2024",effective_from="2026-12-17",effective_to="2026-12-18",sha256="a"*64,reviewed_by="fixture")
    return Chunk(id="a",document=doc,page=1,ordinal=0,text="R7.2 Registration is mandatory. Regular students may register for 14 optional tokens. Lateral students may register for 10 optional tokens.")

def test_natural_question_keeps_clause_context():
    c=fixture()
    req=Ask(question="How many optional tokens can regular students register for?",scheme="2024",mode="research",as_of="2026-12-17")
    options=evidence_options(req,[c])
    assert options and options[0][0]==c.text

def test_unrelated_question_abstains():
    req=Ask(question="What is my password?",scheme="2024",mode="research",as_of="2026-12-17")
    assert not evidence_options(req,[fixture()])

def test_research_invalid_model_output_does_not_answer(monkeypatch):
    from campusai import generation
    c=fixture()
    req=Ask(question="How many optional tokens?",scheme="2024",mode="research",as_of="2026-12-17")
    monkeypatch.setattr(generation,"ollama",lambda _: "malformed")
    assert LocalGenerator().answer(req,[c])==[]
    monkeypatch.setattr(generation,"ollama",lambda _: '{"evidence_ids":[1]}')
    claims=LocalGenerator().answer(req,[c])
    assert grounded_claims(req,[c],claims)
