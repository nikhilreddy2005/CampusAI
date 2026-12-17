import json
from pathlib import Path
from campusai.clauses import requested_clauses

ROOT=Path(__file__).resolve().parents[1]
def test_natural_benchmark_does_not_leak_clause_numbers():
    base=json.loads((ROOT/"data/research/benchmark.json").read_text(encoding="utf-8"))
    natural=json.loads((ROOT/"data/research/natural-benchmark.json").read_text(encoding="utf-8"))
    assert len(base)==len(natural)==19
    for a,b in zip(base,natural):
        assert b["annotation"]["parent_case"]==a["id"]
        assert a["expected_documents"]==b["expected_documents"]
        assert a["answer_contains"]==b["answer_contains"]
        assert a["request"]["scheme"]==b["request"]["scheme"]
        assert a["request"]["as_of"]==b["request"]["as_of"]
        assert not requested_clauses(b["request"]["question"])
        assert a["request"]["question"]!=b["request"]["question"]
