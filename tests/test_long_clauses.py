from campusai.clauses import research_page_parts,clause_excerpts
from campusai.catalog import split_text
from campusai.models import Ask,Chunk,Document
from campusai.generation import evidence_options,source_claim
from campusai.service import grounded_claims

def test_research_section_preserves_late_subitems():
    page="R9.5 Prior rule. "+"R10.1 "+("A fictional example of procedural text appears here. "*21)+"Regular students need 120 tokens. Lateral students need 90 tokens. R10.2 Other rule."
    parts=list(research_page_parts(page))
    body=next(s for s in parts if s.startswith("R10.1"))
    assert "120 tokens" in body and "90 tokens" in body
    assert "R10.2" not in body and body in " ".join(page.split())
    assert not any("R10.1" in p and "90 tokens" in p for p in split_text(page))
    d=Document(id="fixture",version="v1",title="Fictional regression fixture",path="f.txt",source_url="https://gecskp.ac.in/f.pdf",status="research",scheme="2024",effective_from="2026-12-17",effective_to="2026-12-18",sha256="a"*64,reviewed_by="fixture")
    c=Chunk(id="full",document=d,page=1,ordinal=0,text=body)
    short=Chunk(id="short",document=d,page=1,ordinal=1,text=body[:500])
    req=Ask(question="What does R10.1 state about tokens?",scheme="2024",mode="research",as_of="2026-12-17")
    opts=evidence_options(req,[short,c])
    assert len(opts)==1 and opts[0][1].id=="full"
    assert grounded_claims(req,[c],[source_claim(body,c)])
