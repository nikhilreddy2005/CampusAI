from pathlib import Path
from fastapi.testclient import TestClient
from campusai.catalog import ingest
from campusai.baseline import LexicalRetriever,ExtractiveGenerator
from campusai.service import Service

ROOT=Path(__file__).resolve().parents[1]
def test_catalog_metadata_only(tmp_path,monkeypatch):
    from campusai import api
    db=tmp_path/"test.sqlite3"
    ingest(ROOT/"data/starter-manifest.json",db)
    monkeypatch.setattr(api,"Service",lambda:Service(LexicalRetriever(db),ExtractiveGenerator(),engine="extractive"))
    with TestClient(api.app) as client:
        docs=client.get("/catalog").json()["documents"]
        assert len(docs)==6
        assert {d["status"] for d in docs}=={"demo","reference"}
        assert all(not ({"path","reviewed_by","text","sha256"} & set(d)) for d in docs)
        result=client.post("/ask",json={"question":"When does the simulated course registration window close?","scheme":"2024","as_of":"2026-12-17","mode":"demo"}).json()
        assert result["method"]=="extractive"
