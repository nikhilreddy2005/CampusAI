import json
from pathlib import Path
from fastapi.testclient import TestClient
from campusai import config
from campusai.catalog import ingest
from campusai.baseline import LexicalRetriever, ExtractiveGenerator
from campusai.service import Service
from campusai.models import Ask

DEMO=Path(__file__).resolve().parents[1]/"data"/"demo"

def test_demo_baseline(tmp_path):
    db=tmp_path/"test.sqlite3"
    ingest(DEMO/"manifest.json",db)
    service=Service(LexicalRetriever(db),ExtractiveGenerator(),engine="extractive")
    for case in json.loads((DEMO/"benchmark.json").read_text()):
        answer=service.ask(Ask.model_validate({**case["request"],"mode":"demo"}))
        if not case["expected_documents"]:
            assert answer.status=="abstained",case["id"]
        else:
            assert answer.status=="answered",case["id"]
            assert all(term.lower() in " ".join(c.text for c in answer.claims).lower() for term in case["answer_contains"]),case["id"]
            assert all(c.citation.document_id in case["expected_documents"] for c in answer.claims)
            assert all(c.text==c.citation.quote for c in answer.claims)

def test_api_with_local_baseline(tmp_path,monkeypatch):
    from campusai import api
    db=tmp_path/"test.sqlite3"
    ingest(DEMO/"manifest.json",db)
    monkeypatch.setattr(api,"Service",lambda: Service(LexicalRetriever(db),ExtractiveGenerator(),engine="extractive"))
    with TestClient(api.app) as client:
        assert client.get("/health").json()["engine"]=="extractive"
        request={"question":"When does the simulated course registration window close?","scheme":"2024","as_of":"2026-12-17","mode":"demo"}
        response=client.post("/ask",json=request)
        assert response.status_code==200
        assert response.json()["claims"][0]["citation"]["version"]=="2"
        assert client.post("/ask",json={**request,"mode":"verified"}).json()["status"]=="abstained"
        assert client.post("/ask",json={**request,"scheme":"invalid"}).status_code==422
