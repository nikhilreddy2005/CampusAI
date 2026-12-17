import pytest
from campusai.models import Document,Ask
from campusai.catalog import applicable

def test_research_not_verified():
    data=dict(id="r",version="snapshot",title="Research",path="r.pdf",source_url="https://gecskp.ac.in/pdf/example.pdf",
        status="research",scheme="2019",effective_from="2026-12-17",effective_to="2026-12-18",
        sha256="a"*64,reviewed_by="Mirror")
    doc=Document(**data)
    req=Ask(question="test query",scheme="2019",as_of="2026-12-17",mode="research")
    assert applicable(doc,req)
    assert not applicable(doc,req.model_copy(update={"mode":"verified"}))
    assert not applicable(doc,Ask(question="test query",scheme="2019",as_of="2026-12-18",mode="research"))
    with pytest.raises(ValueError):
        Document(**{**data,"status":"verified"})
    with pytest.raises(ValueError):
        Document(**{**data,"sha256":None})
