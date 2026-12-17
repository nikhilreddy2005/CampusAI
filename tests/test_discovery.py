import importlib.util
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("discover_sources",ROOT/"scripts/discover_sources.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def test_link_filters():
    html='<a href="/KTU-syllabus.pdf#page=2">Syllabus</a><a href="https://evil.test/KTU.pdf">Bad</a><a href="/KTU.html">HTML</a><a href="http://gecskp.ac.in/KTU.pdf">HTTP</a><a href="/faculty-photo.pdf">Photo</a>'
    result=list(m.extract("https://gecskp.ac.in/rules.php",html,{"gecskp.ac.in"}))
    assert len(result)==1
    assert result[0]["url"]=="https://gecskp.ac.in/KTU-syllabus.pdf"
    assert result[0]["status"]=="unverified"

def test_question_bank_is_not_gold():
    rows=json.loads((ROOT/"data/sources/question-bank-200.json").read_text(encoding="utf-8"))["questions"]
    assert len(rows)==len({r["id"] for r in rows})==len({r["question"] for r in rows})==200
    assert all(r["expected_evidence"] is None and r["status"]=="unannotated" for r in rows)
