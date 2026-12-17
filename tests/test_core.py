import json
from datetime import date
from pathlib import Path
import pytest
from campusai.catalog import applicable, ingest, load_chunks, split_text
from campusai.models import Ask, Document
from campusai.generation import validate_claims
from campusai.retrieval import rrf
from campusai.service import Service

DEMO = Path(__file__).resolve().parents[1]/"data"/"demo"/"manifest.json"

@pytest.fixture
def chunks(tmp_path):
    db = tmp_path/"catalog.sqlite3"
    assert ingest(DEMO,db)=={"documents":4,"chunks":4}
    return load_chunks(db)

def test_chunks():
    assert list(split_text("a b c d e",3,1))==["a b c","c d e"]
    with pytest.raises(ValueError):
        list(split_text("a",3,3))

def test_scope_and_dates(chunks):
    req = Ask(question="registration deadline",scheme="2024",as_of=date(2026,7,1),mode="demo")
    assert [(c.document.id,c.document.version) for c in chunks if applicable(c.document,req)]==[("registration-2024","2")]
    assert not any(applicable(c.document,req.model_copy(update={"mode":"verified"})) for c in chunks)
    assert {c.document.id for c in chunks if applicable(c.document,req.model_copy(update={"semester":3}))}=={"registration-2024","lab-2024-s3"}
    assert {c.document.id for c in chunks if applicable(c.document,req.model_copy(update={"scheme":"2019"}))}=={"registration-2019"}

def test_fusion():
    assert rrf([["a","b"],["b","c"]])[0]=="b"

def test_quotes(chunks):
    c=chunks[0]
    quote=c.text[:70]
    raw=json.dumps({"claims":[{"text":"Demo statement","chunk_id":c.id,"quote":quote}]})
    assert validate_claims(raw,[c])[0].citation.quote==quote.strip()
    assert validate_claims(raw,[])==[]
    assert validate_claims('{"claims":[{"text":"x","chunk_id":"fake","quote":"made up quotation"}]}',[c])==[]
    assert validate_claims("not-json",[c])==[]

def test_unverified_metadata():
    with pytest.raises(ValueError):
        Document(id="x",version="1",title="x",path="x.txt",status="verified",scheme="all",effective_from="2026-01-01",source_url="https://example.org")

def test_atomic_ingest(tmp_path):
    db=tmp_path/"catalog.sqlite3"
    ingest(DEMO,db)
    manifest=tmp_path/"bad.json"
    manifest.write_text(json.dumps({"documents":[{"id":"bad","version":"1","title":"Bad","path":"missing.txt","status":"demo","scheme":"all","effective_from":"2026-01-01"}]}))
    with pytest.raises(FileNotFoundError):
        ingest(manifest,db)
    assert len(load_chunks(db))==4

def test_service_no_evidence(chunks):
    class FakeRetriever:
        def __init__(self):
            self.chunks={c.id:c for c in chunks}
        def search(self,request,query=None):
            return []
    class FakeGenerator:
        def answer(self,*args):
            raise AssertionError("must not generate without evidence")
        def rewrite(self,*args):
            raise AssertionError("must not rewrite when no applicable sources")
    result=Service(FakeRetriever(),FakeGenerator()).ask(Ask(question="test question",scheme="2024",mode="verified"))
    assert result.status=="abstained" and result.attempts==1

def test_bounded_correction(chunks):
    c=next(c for c in chunks if c.document.id=="registration-2024" and c.document.version=="2")
    class FakeRetriever:
        def __init__(self):
            self.chunks={c.id:c}
        def search(self,request,query=None):
            return [c] if query=="registration deadline" else []
    class FakeGenerator:
        def rewrite(self,question):
            return "registration deadline"
        def answer(self,request,chunks):
            return validate_claims(json.dumps({"claims":[{"text":"The simulated course registration window closes on 15 January 2027.","chunk_id":c.id,"quote":"The simulated course registration window closes on 15 January 2027."}]}),chunks)
    result=Service(FakeRetriever(),FakeGenerator()).ask(Ask(question="When can I register?",scheme="2024",as_of="2026-12-17",mode="demo"))
    assert result.status=="answered" and result.attempts==2
