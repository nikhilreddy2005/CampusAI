from types import SimpleNamespace
from campusai.clauses import requested_clauses,clause_candidates,clause_excerpts
from campusai.models import Ask

def test_exact_marker():
    assert requested_clauses("R 6. 1 and R6.10")=={(6,1),(6,10)}
    assert requested_clauses("AR6.1 R6.10.2")==set()

def test_clause_scope():
    req=Ask(question="Explain R6.1",scheme="2024",mode="research")
    a=SimpleNamespace(text="R6.1 Relevant clause.")
    b=SimpleNamespace(text="R6.10 Another clause.")
    assert clause_candidates(req,[a,b])==[a]
    assert clause_candidates(req,[b])==[]
    assert clause_candidates(req.model_copy(update={"mode":"demo"}),[a,b])==[a,b]

def test_excerpt_contiguous():
    text="Header R 3.1 The programme normally lasts four years. R3.2 The maximum duration differs."
    assert list(clause_excerpts(text,{(3,1)}))==["R 3.1 The programme normally lasts four years."]
