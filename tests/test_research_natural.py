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

def test_contents_listing_cannot_support_an_answer():
    from campusai.generation import source_claim, is_index_listing
    text = "Course registration .................. 18 Transfer rules .................... 21"
    c = fixture().model_copy(update={"text": text})
    req = Ask(question="What are the transfer rules?", scheme="2024", mode="research", as_of="2026-12-17")
    assert not evidence_options(req, [c])
    assert not grounded_claims(req, [c], [source_claim(text,c)])
    assert not is_index_listing("R 4.2 Transfer rules apply to students aged 18 and above.")

def test_format_requires_format_evidence():
    c = fixture().model_copy(update={"text": "R3.2 Registration forms earn 12 activity points."})
    for field, value in [("font size", "12 pt font"), ("ink colour", "blue ink")]:
        req = Ask(question=f"What {field} is required for registration forms?",
                  scheme="2024",mode="research",as_of="2026-12-17")
        assert not evidence_options(req,[c])
        supported = c.model_copy(update={"text": f"R3.2 Registration forms require {value}."})
        assert evidence_options(req,[supported]) == [(supported.text, supported)]

def test_multiple_items_and_chapter_boundary():
    req = Ask(question="If several awards qualify, which count for bonus marks?",
              scheme="2024",mode="research",as_of="2026-12-17")
    text = "R1.2 Only the highest award counts for bonus marks."
    c = fixture().model_copy(update={"text": "R1.1 Bonus marks apply to all papers. " + text + " 2. Minor in Engineering"})
    assert evidence_options(req,[c]) == [(text,c)]

def test_count_prefers_requested_units_over_cohort():
    right = fixture()
    wrong = right.model_copy(update={"id": "b", "text": "R7.3 Lateral students receive 44 transfer credits."})
    req = Ask(question="How many optional tokens can lateral students register for?",
              scheme="2024", mode="research", as_of="2026-12-17")
    assert evidence_options(req, [wrong, right]) == [(right.text, right)]
    lateral = req.model_copy(update={"question": "How many optional tokens does a lateral-entry student receive?"})
    assert evidence_options(lateral, [wrong]) == []
    assert evidence_options(lateral, [wrong, right]) == [(right.text, right)]

def test_research_invalid_model_output_does_not_answer(monkeypatch):
    from campusai import generation
    c=fixture()
    req=Ask(question="How many optional tokens?",scheme="2024",mode="research",as_of="2026-12-17")
    monkeypatch.setattr(generation,"ollama",lambda _, **kwargs: "malformed")
    assert LocalGenerator().answer(req,[c])==[]
    monkeypatch.setattr(generation,"ollama",lambda _, **kwargs: '{"evidence_ids":[1]}')
    claims=LocalGenerator().answer(req,[c])
    assert grounded_claims(req,[c],claims)

def test_single_candidate_schema_and_validation(monkeypatch):
    import json
    import httpx
    from campusai import generation

    def post(url, **kwargs):
        payload = kwargs["json"]
        constraint = payload["format"]["properties"]["evidence_ids"]
        assert constraint["items"]["enum"] == [1]
        assert constraint["minItems"] == 0 and constraint["maxItems"] == 1
        return httpx.Response(200, request=httpx.Request("POST", url),
                              json={"message": {"content": json.dumps({"evidence_ids": ids})}})

    monkeypatch.setattr(generation.httpx, "post", post)
    req = Ask(question="How many optional tokens?", scheme="2024",
              mode="research", as_of="2026-12-17")
    for ids in ([3], [], [1]):
        claims = LocalGenerator().answer(req, [fixture()])
        assert bool(claims) == (ids == [1])

def test_attribute_guard_at_final_boundary():
    from campusai.generation import source_claim
    c = fixture()
    req = Ask(question="Which courier handles registration?", scheme="2024",
              mode="research", as_of="2026-12-17")
    assert not grounded_claims(req, [c], [source_claim(c.text, c)])
    supported = c.model_copy(update={"text":"R7.2 Send registration by registered post."})
    assert grounded_claims(req, [supported], [source_claim(supported.text, supported)])
