import importlib.util
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("screen_discovered",ROOT/"scripts/screen_discovered.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def test_exclude_personal_lists():
    assert m.restricted({"title":"Faculty list Academic Year","url":"https://example.org/a.pdf"})
    assert m.restricted({"title":"B.Tech passout students list","url":"https://example.org/students.pdf"})
    assert m.restricted({"title":"View","url":"https://example.org/placement_2025.pdf"})
    assert not m.restricted({"title":"CSE academic curriculum","url":"https://example.org/curriculum.pdf"})

def test_curated_scope():
    rows=json.loads((ROOT/"data/sources/curated-expansion.json").read_text(encoding="utf-8"))["sources"]
    assert len(rows)==len({r["id"] for r in rows})==18
    assert all(r["status"]=="unverified" and not m.restricted(r) for r in rows)

def test_review_inventory_is_distinct_and_unverified():
    from scripts.academic_inventory import inventory
    rows = inventory()
    assert len(rows) == len({r["sha256"] for r in rows})
    assert all(r["status"] == "unverified" and r["urls"] for r in rows)
    assert sum(r["check"] == "review corpus" for r in rows) == 12


def test_changed_pdf_is_rejected_before_parsing():
    import httpx
    from scripts.sample_inventory import examine
    transport = httpx.MockTransport(lambda request: httpx.Response(200, content=b"%PDF-changed"))
    with httpx.Client(transport=transport) as client:
        assert examine(client, "https://example.org/file.pdf", "0"*64) == {"result": "changed"}


def test_prospective_cases_are_separate():
    rows = json.loads((ROOT/"data/research/prospective-benchmark.json").read_text())
    known = {r["request"]["question"].strip().casefold()
             for path in (ROOT/"data/research").glob("*benchmark.json")
             if path.name != "prospective-benchmark.json"
             for r in json.loads(path.read_text(encoding="utf8"))}
    questions = {r["request"]["question"].strip().casefold() for r in rows}
    assert len(questions) == len(rows) == 12
    assert not questions.intersection(known)
    assert sum(bool(r["expected_documents"]) for r in rows) == 6

def test_review_queue_has_200_sampled_distinct_candidates():
    from scripts.academic_inventory import inventory, review_set
    rows = inventory()
    queue = review_set(rows)
    assert len(queue) == len({r["sha256"] for r in queue}) == 200
    assert queue == review_set(list(reversed(rows)))
    assert all(r["check"] != "PDF header only" for r in queue)
    assert sum(r["check"] == "review corpus" for r in queue) == 12
