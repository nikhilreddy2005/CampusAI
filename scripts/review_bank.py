"""First-pass source annotations, independent of system predictions. No gold promotion."""
from collections import Counter
import hashlib
import json
import re
import sqlite3
from scripts.review_corpus import DB, DATA

# Each pair of lines covers ten topics, first 2019 then 2024.
# A dash means unresolved. A reference identifies a passage for review,
# without claiming it answers every part of the question.
REFERENCES = """
2.1 - - - 2.3 2.3 - 9.1 10.1 -
2.1 - 1.1 3.2 2.3 2.3 14.1 20.1 21.1 -
3.1 3.2 - 3.3 3.6 - - 3.5 3.4 3.9
3.1 4.1 4.1 3.5 11.1 - 10.1 3.12 3.15 3.45
6.8 - - 6.9 - - - 6.7 6.9 -
7.31 - - 3.42 - 3.43 - 7.13 3.42 3.22
6.17 6.17 6.17 6.17 - - - 7.1 7.1 7.1
7.30 7.30 7.30 7.30 - - 13.4 12.3 12.2 14.3
8.1 8.1 6.4 8.1 8.2 8.2 6.7 - 8.1 -
6.1 6.1 5.6 6.2 6.2 6.3 7.12 7.7 6.1 -
6.4 6.4 6.1 6.1 6.12 6.12 6.12 - - -
7.5 7.4 7.4 7.4 7.17 7.17 7.17 7.4 7.4 -
6.16 6.16 6.21 6.21 6.21 6.21 - - 6.18 6.19
7.21 7.21 9.1 9.1 9.1 9.5 - - 7.29 -
12.1 12.4 12.1 12.6 11.1 11.4 11.8 11.7 12.6 11.5
16.1 16.2 16.8 16.5 15.3 15.8 15.13 15.12 17.9 17.5
- - - - - - - - - -
23.6 23.3 23.5 24.1 - - - - 10.1 10.1
- 6.13 - 6.22 6.19 6.20 - 6.10 4.1 -
3.6 7.19 - 7.11 - 7.23 11.2 11.1 5.1 25.1
"""


def annotate():
    source = (DATA / "sources/question-bank-200.json").read_text(encoding="utf8")
    if hashlib.sha256(source.encode()).hexdigest() != "aebbd0ffec75eacc62da422713083981ec068c1e43a6bcc8359d5a633bc01169":
        raise ValueError("Recheck mapping after question bank changes")
    bank = json.loads(source)["questions"]
    notes = json.loads((DATA / "research/snapshot-notes.json").read_text())
    pages = {}
    with sqlite3.connect(DB.as_uri() + "?mode=ro", uri=True) as db:
        for scheme in ("2019", "2024"):
            pages[scheme] = list(db.execute("SELECT * FROM pages WHERE doc LIKE ? ORDER BY page", ("regulations-" + scheme + "-%",)))
    if not all(pages.values()):
        raise ValueError("Missing source pages")
    lines = [line.split() for line in REFERENCES.strip().splitlines()]
    if len(lines) != 20 or any(len(line) != 10 for line in lines):
        raise ValueError("Invalid topic mapping")
    for i, row in enumerate(bank):
        scheme = ("2019", "2024")[i % 2]
        if row["scheme"] != scheme or row["question"].split("about ")[-1] != bank[i ^ 1]["question"].split("about ")[-1]:
            raise ValueError(row["id"])
        ref = lines[2 * (i // 20) + i % 2][i // 2 % 10]
        evidence = []
        if ref != "-":
            pattern = re.compile(r"(?<!\w)R\s*\.?\s*" + ref.replace(".", r"\s*\.\s*") + r"(?!\d|\.\d)")
            for doc, digest, page, body in pages[scheme]:
                for match in pattern.finditer(body):
                    rest = body[match.end():]
                    if not re.match(r"[A-Za-z0-9]", rest.lstrip()):
                        continue
                    end = re.search(r"(?<!\w)R\s*\.?\s*\d+\s*\.\s*\d+", rest)
                    stop = match.end() + end.start() if end else len(body)
                    quote = body[match.start():stop].strip()
                    if len(quote) >= 36 and not quote.endswith(":"):
                        evidence.append(dict(doc=doc, sha256=digest, page=page, clause="R"+ref, quote=quote))
        note = notes[scheme].get(ref) if len(evidence) == 1 else None
        yield dict(id=row["id"], scheme=scheme, question=row["question"],
                   status="draft-note" if note else "review-passage" if evidence else "unresolved",
                   snapshot_note=note, passages=evidence, gold_answer=None, reviewer=None)


if __name__ == "__main__":
    rows = list(annotate())
    out = DATA / "private/bank-review-draft.json"
    out.write_text(json.dumps(rows, indent=2), encoding="utf8")
    blank = DATA / "private/blind-review-200.json"
    if not blank.exists():
        with blank.open("x", encoding="utf8") as f:
            json.dump({"scope": "Fixed regulation copies observed 2026-12-17 only",
                       "reviews": [dict(id=r["id"], question=r["question"], scheme=r["scheme"],
                                        decision=None, reason=None, evidence=[], gold_answer=None,
                                        reviewer=None, independent_review_attested=False)
                                   for r in rows]}, f, indent=2)
    print(Counter(r["status"] for r in rows))
