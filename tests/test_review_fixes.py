from types import SimpleNamespace as Obj
import pytest

from campusai.attributes import attribute_supported
from campusai.clauses import clause_excerpts, heading_keys
from campusai.retrieval import index_key
from campusai.scoring import matches, contains_terms


def test_cross_references_are_not_rules():
    text = "R9.1 to 9.12. 3. Structure of B.Tech. Program."
    assert not heading_keys(text)
    assert not heading_keys("R6.23. The assessment of the MOOCs shall follow the provider.")
    body = "R11.7 See R6.1 to R6.23. Other requirements apply."
    assert list(clause_excerpts(body + " R11.8 Next heading.", {(11, 7)})) == [body]
    assert not heading_keys("As per R6.1 the test is required.")


def test_unrelated_clause_and_topic():
    question = "Can grace marks apply to a challenge examination?"
    assert not attribute_supported(question, "Grace marks apply to theory papers.")
    assert attribute_supported(question, "Challenge courses are excluded from grace marks.")
    assert not attribute_supported("What does R10.1 say about activity points?",
                                   "R10.1 Migration to the University is permitted.")
    assert not attribute_supported("Can I receive grace marks for a challenge course?",
                                   "Challenge course credits are excluded from GPA.")


@pytest.mark.parametrize("method", ["UPI", "credit card", "cheque", "cash"])
def test_amount_cannot_substitute_for_payment_method(method):
    question = f"Can students pay the application fee by {method}?"
    assert not attribute_supported(question, "The fee is Rs 200.")
    assert attribute_supported(question, f"The application fee cannot be paid by {method}.")


def test_strict_all_claims_and_boundaries():
    case = dict(expected_documents=["d"], answer_contains=["15", "credits"],
                annotation=dict(clause="R1.2", physical_page_candidate=3))

    def claim(text, page=3):
        return Obj(text=text, citation=Obj(document_id="d", quote=text, page=page))

    def check(*claims):
        return matches(case, Obj(status="answered", claims=claims))

    valid = claim("R1.2 The minimum is 15 credits.")
    assert check(valid)
    assert not check()
    assert not check(valid, claim("R1.3 A course carries 15 credits."))
    assert not check(claim(valid.text, page=2))
    assert not check(claim("R1.2 The minimum is 15."), claim("R1.2 Academic credits are mandatory."))
    assert not contains_terms("There are 115 credits.", ["15"])
    other = claim("R2.1 The minimum is also 15 credits.", page=4)
    case["annotation"]["corroboration"] = [
        dict(physical_page=4, clause="R2.1", sentence="The minimum is also 15 credits.")]
    assert matches(case, Obj(status="answered", claims=[valid, other]))
    assert not check(other)
    assert not check(valid, claim(other.text, page=5))
    assert not check(valid, claim("R2.2 The minimum is also 15 credits.", page=4))


def test_vector_identity_includes_content_model_and_ids():
    chunks = [Obj(id="a"), Obj(id="b")]
    key = index_key("m", chunks, ["1", "2"])
    assert key == index_key("m", chunks[::-1], ["2", "1"])
    assert key != index_key("m", chunks, ["2", "1"])
    assert key != index_key("other", chunks, ["1", "2"])


def test_persistent_index_reopens_without_encoding(tmp_path, monkeypatch):
    import importlib.util
    if importlib.util.find_spec("qdrant_client") is None:
        pytest.skip("Covered in hybrid CI")
    import sys
    from pathlib import Path
    from campusai.catalog import ingest
    from campusai.retrieval import Retriever

    class Encoder:
        def encode(self, texts, **kwargs):
            return Obj(tolist=lambda: [[0.0, 1.0] for text in texts])

    monkeypatch.setitem(sys.modules, "sentence_transformers", Obj(SentenceTransformer=lambda *a, **k: Encoder()))
    monkeypatch.setenv("CAMPUSAI_INDEX_DIR", str(tmp_path / "index"))
    db = tmp_path / "test.sqlite3"
    ingest(Path("data/demo/manifest.json"), db)
    first = Retriever(db)
    first._ensure_index()
    first.index.close()
    second = Retriever(db)
    monkeypatch.setattr("campusai.retrieval.connect", lambda *a: pytest.fail("rebuilt existing index"))
    second._ensure_index()
    try:
        assert second.index.count("chunks", exact=True).count == 4
    finally:
        second.index.close()

@pytest.mark.parametrize("question, evidence", [
    ("Which room number should I visit for grace marks?", "Grace marks requests go to room 204."),
    ("Which video conferencing platform is used?", "The video conferencing platform is Zoom."),
    ("Must applicants provide a photograph?", "Applicants must submit a photograph."),
    ("Which email address should I use?", "The email address is registrar@example.org."),
])
def test_specific_detail_requires_evidence(question, evidence):
    assert not attribute_supported(question, "The grace marks platform accepts requests.")
    assert attribute_supported(question, evidence)

def test_counted_noun_beats_shared_topic():
    from campusai.generation import _research_focus
    options = [(1, 0, "Project changes require approval."), (1, 1, "Only one project application is permitted.")]
    assert _research_focus("Can I submit two project applications?", options) == [options[1]]
