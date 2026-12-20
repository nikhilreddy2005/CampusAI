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
7.31 7.31 - 3.42 - 3.43 - 7.13 3.42 3.22
6.17 6.17 6.17 6.17 - - - 7.1 7.1 7.1
7.30 7.30 7.30 7.30 - - 13.5 12.3 12.2 14.3
8.1 8.1 6.4 8.1 8.2 8.2 6.7 - 8.1 -
6.1 6.1 7.5 6.2 6.2 6.3 7.12 7.7 6.1 16.6
6.4 6.4 6.1 6.1 6.12 6.12 6.12 6.3 6.3 -
7.5 7.4 7.4 7.4 7.17 7.17 7.17 7.4 7.4 -
6.16 6.16 6.21 6.21 6.21 - - - 6.18 6.19
7.21 7.21 9.1 9.1 9.1 9.5 - - 7.29 -
12.1 12.4 12.1 12.6 11.1 11.4 11.8 11.7 12.6 11.5
16.1 16.2 16.8 16.5 15.3 15.8 15.13 15.12 17.9 17.5
- - - - - - - - - 6.23
23.6 23.3 23.5 24.1 - - - - 10.1 10.1
- 6.13 - 6.22 6.18 6.20 - 6.10 4.1 -
3.6 7.19 - 7.11 - 7.23 11.2 11.1 5.1 25.1
"""


QUESTION_NOTES = {
    "assessment-8-2019": "The evaluation table specifies continuous internal evaluation only for the project. The detailed rubric requires the syllabus.",
    "assessment-9-2019": "The seminar is assessed through continuous internal evaluation only. The table gives no marking rubric.",
    "progression-7-2024": "For uninformed long absence, non-first-year students can rejoin within one year of the portal marking. First-year students must request rejoining within two months and by the last working day in the second-semester calendar. This does not cover every readmission route.",
    "registration-2-2024": "Both course and exam registration must follow dates announced in the academic calendar. This clause supplies no semester-specific date.",
    "attendance-10-2024": "For Honours theory courses, failure to meet minimum exam attendance eligibility leads to F instead of FE. Check the separate Minor provision before applying this rule elsewhere.",

    "attendance-3-2024": "Full attendance marks require at least 85% attendance. Lower attendance uses the published bands. Check exact boundaries and approved leave against the original table.",
    "attendance-3-2019": "The default internal assessment table assigns 20% to attendance for theory and drawing/practical courses unless the curriculum specifies otherwise.",
    "grading-3-2019": "SGPA divides the sum of semester credit times grade point by the sum of semester credits, including failed and incomplete courses.",
    "grading-4-2019": "CGPA is the credit-weighted mean through the specified semester. Failed courses count. For lateral entry, exclude semesters one and two.",
    "grading-5-2019": "Failed and incomplete courses count in SGPA. Failed courses also count in CGPA.",
    "administration-5-2019": "After results, students may inspect exam answer books for a prescribed fee and report evaluation discrepancies to the Controller of Examination. Revaluation is separate.",
    "practice-10-2019": "In this historical copy lateral entrants earn the two mandatory activity credits at 75 points. These credits are excluded from CGPA.",
}
PAGE_NOTES = {
    ("2019", 66): (10, "Equivalent percentage mark", "R6.22", "The original copy used ten times CGPA minus 2.5. This is historical only. Check superseding order 1584/2023/KTU and subsequent amendments before use."),
    ("2024", 70): (37, "R 7.33 All matters", None, "Revaluation is governed by the Examination Manual. The procedure continues on page 38."),
    ("2024", 95): (37, "R 7.33 All matters", None, "Scrutiny is governed by the Examination Manual. See the continuation on page 38."),
    ("2024", 4): (7, "B. Tech. with Minor", "R 3.3", "Major alone, major with minor, major with honours, or major with both. The latter three list 185, 185 and 200 credits respectively."),
    ("2019", 19): (3, "R3.7 Every course", None, "The table defines nine categories including professional core, electives, mandatory courses and activities."),
    ("2024", 15): (7, "R 3.3 #Credit", "v. Impact", "The standard curriculum has 170 credits. After eight semesters the relaxation floor is 157 academic plus three activity credits. Minor credits do not count. Seminar, mini project and project/internship remain mandatory. Also check award conditions in R11.1."),
    ("2019", 78): (14, "R11.7 The assessment", "R11.8", "Regular assessment follows the examination provisions. MOOC credit requires certification by the provider."),
    ("2024", 74): (56, "R 16.5 Assessment", "R 16.6", "The clause cites assessment rules for ordinary courses and requires the MOOC certificate within normal programme duration. Review its reference to the minor syllabus."),
    ("2024", 77): (54, "R 15.13 Completion", "ii. If a student", "Earn the prescribed 15 credits within the normal four years or the minor is not awarded."),
    ("2024", 84): (72, "ii. Industrial Training", "25. Ombudsperson", "Nonparticipants in the industrial visit must attend training. Attendance recognition is distinct from credit. No credit amount is established here."),
    ("2019", 38): (11, "The break of study for the start", "Students who require a break", "The startup option allows up to two semesters after semester four, subject to first-year completion. Other grounds differ."),
    ("2019", 39): (11, "Students who require a break", "Students who require break", "Personal grounds require authentic evidence supplied to the principal."),
    ("2019", 16): (3, "Mandatory Courses [", "9 Mandatory Student", "The non-credit block lists environmental sciences, induction training, the Indian Constitution and traditional knowledge."),
    ("2019", 17): (3, "Mandatory Student Activities", None, "The activity block carries two pass/fail credits."),
    ("2024", 71): (55, "i. All B. Tech.", "R 16.2", "All B.Tech students may register for Honours with semester four. Award requirements are separate."),
}
for year, page, stop in [("2019", 8, "Equivalent percentage"), ("2024", 33, "Equivalent Percentage")]:
    for topic in (67, 68):
        PAGE_NOTES[year, topic] = (page, "Classification of B.", stop, "The table lists first class from CGPA 6.5 and first class with distinction from 8.0.")
for topic in range(31, 35):
    PAGE_NOTES["2024", topic] = (37, "Semester Total Credits", "R 7.31",
        "Regular entry has no S3 threshold, 18 S1-S2 credits for S5 and 37 S1-S4 credits for S7. Lateral entry requires 15 S3-S4 credits for S7.")


def cite_segments(passage, chunks):
    """Cover a page quote with contiguous pieces that the review validator can accept."""
    words = passage["quote"].split()
    start = 0
    while start < len(words):
        candidates = []
        for chunk in chunks:
            if chunk["document"]["sha256"] != passage["sha256"]:
                continue
            text = chunk["text"]
            lo, hi = start, len(words)
            while lo < hi:
                mid = (lo + hi + 1) // 2
                if " ".join(words[start:mid]) in text:
                    lo = mid
                else:
                    hi = mid - 1
            if lo > start:
                candidates.append((lo - start, chunk["id"]))
        if not candidates:
            raise ValueError(f"Cannot locate quote on page {passage['page']}")
        count, chunk_id = max(candidates)
        stop = start + count
        quote = " ".join(words[start:stop])
        if len(quote) < 12:
            raise ValueError(f"Fragment too short for validation on page {passage['page']}")
        yield dict(passage, chunk_id=chunk_id, quote=quote)
        start = stop


def review_gap(key):
    """State the missing evidence without inferring a negative answer."""
    area, number, year = key.split("-")
    topic = int(number)
    if area == "admission":
        if topic == 7:
            return "Find the scheme migration order for the intake and both schemes."
        return "Check the admission prospectus and eligibility orders for this intake and entry route."
    if area == "structure":
        if topic == 3:
            return "Check extension orders for backlog cohorts separately from the standard programme duration."
        return "Check the branch curriculum and the rules on non-credit requirements."
    if area == "registration":
        if topic in (2, 3):
            return "Check a dated registration circular and any extension or late-fee order for the semester."
        return "Check branch course prerequisites, semester registration instructions and withdrawal rules."
    if area == "progression":
        return "Check readmission orders." if topic == 7 else "Look for a waiver order with explicit scope and duration."
    if area == "attendance":
        if topic == 8:
            return "Verify an attendance appeal channel separately from complaints about internal marks."
        return "Check the dedicated Minor and Honours attendance provisions."
    if area == "practice":
        if topic <= 4:
            return "Obtain the scheme-specific internship or industrial training guidelines."
        if topic == 9:
            return "Obtain activity point guidelines with the categories and caps."
        return "Check the programme project syllabus and assessment rubric for both phases."
    if area == "assessment":
        return "Check the course-specific assessment scheme and syllabus."
    if area == "administration":
        return {1: "Check the university order approving the academic calendar.",
                3: "Distinguish cancellation of an exam from cancellation of student registration.",
                7: "Obtain the provisional certificate issue instructions.",
                10: "Check the grievance regulations applicable to this intake."}[topic]
    raise ValueError("Missing research follow-up for " + key)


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
    catalog = DATA.parent / ".local/research.sqlite3"
    chunks = {}
    with sqlite3.connect(catalog.as_uri() + "?mode=ro", uri=True) as con:
        for (payload,) in con.execute("SELECT data FROM chunks ORDER BY id"):
            chunk = json.loads(payload)
            chunks.setdefault((chunk["document"]["id"], chunk["page"]), []).append(chunk)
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
                    if not re.match(r"[A-Za-z0-9]", rest.lstrip()) or re.match(r"to +[0-9]", rest.lstrip()):
                        continue
                    end = re.search(r"(?<!\w)R\s*\.?\s*\d+\s*\.\s*\d+", rest)
                    stop = match.end() + end.start() if end else len(body)
                    quote = body[match.start():stop].strip()
                    if len(quote) >= 36 and not quote.endswith(":"):
                        evidence.append(dict(doc=doc, sha256=digest, page=page, clause="R"+ref, quote=quote))
        note = notes[scheme].get(ref) if len(evidence) == 1 else None
        # Physical page continuations and tables often lack numbered headers.
        supplement = PAGE_NOTES.get((scheme, i // 2 + 1))
        if supplement:
            page_number, start, stop, note = supplement
            doc, digest, page, body = next(v for v in pages[scheme] if v[2] == page_number)
            begin = body.index(start)
            finish = body.index(stop, begin) if stop else len(body)
            evidence.append(dict(doc=doc, sha256=digest, page=page, clause=None, quote=body[begin:finish].strip()))
        if scheme == "2024" and i // 2 + 1 in (70, 95):
            doc, digest, page, body = next(v for v in pages[scheme] if v[2] == 38)
            quote = body[body.index("related procedures"):body.index("R 7.34")].strip()
            evidence.append(dict(doc=doc, sha256=digest, page=page, clause=None, quote=quote))
        if row["id"] in {"grading-4-2019", "grading-5-2019"}:
            doc, digest, page, body = next(v for v in pages[scheme] if v[2] == 10)
            evidence.append(dict(doc=doc, sha256=digest, page=page, clause=None,
                                 quote=body[body.index("curriculum up to"):body.index("Equivalent percentage")].strip()))
        if evidence:
            note = QUESTION_NOTES.get(row["id"], note)
            evidence = [piece for e in evidence for piece in cite_segments(e, chunks[e["doc"], e["page"]])]
        yield dict(id=row["id"], scheme=scheme, question=row["question"],
                   status="draft-note" if note else "review-passage" if evidence else "unresolved",
                   snapshot_note=note, follow_up=None if note else review_gap(row["id"]), passages=evidence, gold_answer=None, reviewer=None)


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
