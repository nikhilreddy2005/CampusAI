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
