from types import SimpleNamespace
from scripts.benchmark_research_rag import supports


def test_number_must_be_in_target_clause_body():
    case = {"annotation": {"clause": "R15.8"}, "answer_contains": ["15"]}
    def check(text):
        return supports(case, SimpleNamespace(citation=SimpleNamespace(quote=text)))
    assert not check("R15.8 There is no credit amount here.")
    assert not check("R15.8 Students earn 115 credits.")
    assert not check("R15.8 Minor programme eligibility. R15.9 A total of 15 credits.")
    assert check("R15.8 Students earn 15 credits.")
