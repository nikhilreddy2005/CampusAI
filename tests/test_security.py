from pathlib import Path
from types import SimpleNamespace
import json
import pytest
from fastapi.testclient import TestClient
from campusai.catalog import ingest,load_chunks,applicable
from campusai.models import Ask,Document,Claim
from campusai.service import grounded_claims,Service
from campusai.generation import source_claim
from campusai.baseline import LexicalRetriever,ExtractiveGenerator
from campusai.clauses import requested_clauses

ROOT=Path(__file__).resolve().parents[1]
@pytest.fixture
def chunks(tmp_path):
    db=tmp_path/"test.sqlite3"
    ingest(ROOT/"data/starter-manifest.json",db)
    return load_chunks(db)

def test_forged_or_cross_scope_claims(chunks):
    req=Ask(question="registration",scheme="2024",as_of="2026-12-17",mode="demo")
    c=next(c for c in chunks if applicable(c.document,req))
    quote=c.text[:50].strip()
    good=source_claim(quote,c)
    forged=good.model_copy(update={"citation":good.citation.model_copy(update={"title":"Fake title","page":999})})
    clean=grounded_claims(req,[c],[forged])
    assert clean[0].citation.title==c.document.title and clean[0].citation.page==c.page
    assert not grounded_claims(req,[c],[good.model_copy(update={"text":"Unsupported conclusion"})])
    assert not grounded_claims(req,[],[good])
    assert not grounded_claims(req.model_copy(update={"mode":"verified"}),[c],[good])
    assert not grounded_claims(req,[c],[good.model_copy(update={"citation":good.citation.model_copy(update={"quote":"Fabricated evidence"})})])

@pytest.mark.parametrize("url",["http://ktu.edu.in/a","https://ktu.edu.in:444/a","https://user:secret@ktu.edu.in/a","https://ktu.edu.in.evil.test/a"])
def test_verified_url_rejects_unsafe_sources(url):
    with pytest.raises(ValueError):
        Document(id="d",version="v",title="test",path="d.txt",status="verified",scheme="all",
            effective_from="2026-01-01",source_url=url,sha256="a"*64,reviewed_by="reviewer")

def test_ingestion_refuses_escape_and_bad_checksum(tmp_path):
    outside=tmp_path/"outside.txt"
    outside.write_text("Outside content")
    root=tmp_path/"manifest"
    root.mkdir()
    manifest=root/"manifest.json"
    doc=dict(id="d",version="v",title="d",path="../outside.txt",status="demo",scheme="all",effective_from="2026-01-01")
    manifest.write_text(json.dumps({"documents":[doc]}))
    with pytest.raises(ValueError,match="escapes"):
        ingest(manifest,tmp_path/"db")
    (root/"d.txt").write_text("Document")
    manifest.write_text(json.dumps({"documents":[{**doc,"path":"d.txt","sha256":"a"*64}]}))
    with pytest.raises(ValueError,match="Checksum"):
        ingest(manifest,tmp_path/"db")

def test_untrusted_host_rejected(tmp_path,monkeypatch):
    from campusai import api
    db=tmp_path/"test.sqlite3"
    ingest(ROOT/"data/starter-manifest.json",db)
    monkeypatch.setattr(api,"Service",lambda:Service(LexicalRetriever(db),ExtractiveGenerator(),engine="extractive"))
    with TestClient(api.app) as client:
        assert client.get("/health",headers={"host":"evil.example"}).status_code==400
        assert client.get("/health").status_code==200

def test_dotted_clause():
    assert requested_clauses("R.6.19 and R 6. 19")=={(6,19)}
    assert requested_clauses("R.6.19.2")==set()
