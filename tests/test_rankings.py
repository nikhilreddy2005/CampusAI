from campusai.retrieval import select_rankings
from campusai.baseline import LexicalRetriever
from campusai.catalog import ingest
from campusai.models import Ask
from pathlib import Path
import pytest

def test_strategy_selection():
    assert select_rankings(["x","y"],["y","z"],"dense")==["x","y"]
    assert select_rankings(["x","y"],["y","z"],"bm25")==["y","z"]
    assert select_rankings(["x","y"],["y","z"],"hybrid")[0]=="y"
    assert select_rankings(["x","y"],["y","z"],"hybrid-rerank")[0]=="y"
    with pytest.raises(ValueError):
        select_rankings([],[],"invalid")

def test_shared_bm25_without_models(tmp_path,monkeypatch):
    from campusai.retrieval import Retriever
    db=tmp_path/"catalog.sqlite3"
    ingest(Path(__file__).resolve().parents[1]/"data"/"demo"/"manifest.json",db)
    monkeypatch.setenv("CAMPUSAI_RETRIEVAL","bm25")
    r=Retriever(db)
    b=LexicalRetriever(db)
    req=Ask(question="registration deadline",scheme="2019",as_of="2026-12-17",mode="demo")
    assert [c.id for c in r.search(req)]==[c.id for c in b.search(req)]
    assert r.encoder is None
