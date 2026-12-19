"""Extract conservative single-line course candidates for review, never for live ingestion."""
import hashlib
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "discovered-c93eb2300d9a32c0ecc2": ("2019", "84d1c4480b3e147ac9f551bb2968aeb1ef0ba4bc3d0134c41a3975fb3b972b18"),
    "discovered-7dbe82099cc5fe4dc437": ("2024", "3b2873db3c34b60955857bf679e74e1e3a424d5fb50d2715e79674a9d43f8b25"),
}
ROMAN = "I II III IV V VI VII VIII".split()
ORDINAL = "FIRST SECOND THIRD FOURTH FIFTH SIXTH SEVENTH EIGHTH".split()
OLD = re.compile(r"[A-Z] ([A-Z]{3}\s?\d{3}) ([A-Z][A-Z &,'/-]+) \d-\d-\d (\d) (\d)")
NEW = re.compile(r"\d+ [A-Z] ([A-Z]{5}\d{3}) [A-Z]{2,3} [A-Z]{2,3} (.+?) (?:\d ){4}\d+(?:\.\d+)? \d+ \d+ (\d) (\d)")


def rows(text, scheme):
    semester = None
    for line in text.splitlines():
        s = " ".join(line.split())
        if s.startswith("SEMESTER ") and s[9:] in ROMAN:
            semester = ROMAN.index(s[9:]) + 1
        elif s.split()[:1] and s.split()[0] in ORDINAL and " SEMESTER (" in s:
            semester = ORDINAL.index(s.split()[0]) + 1
        elif s.startswith(("TOTAL", "Total", "PROGRAM ELECTIVE", "OPEN ELECTIVE", "Note:")):
            semester = None
        elif semester:
            m = (OLD if scheme == "2019" else NEW).fullmatch(s)
            if not m:
                continue
            code, title, a, b = m.groups()
            if re.search(r"\b(?:[A-Z] ){3}", title) or title.endswith((",", "-", "&")):
                continue
            credits, hours = (b, a) if scheme == "2019" else (a, b)
            yield dict(semester=semester, code=code.replace(" ", ""), title=title,
                       credits=int(credits), hours=int(hours), source_row=s)


def main():
    root = ROOT / "data/private/curated"
    result = []
    for source, (scheme, expected) in SOURCES.items():
        path = (root / (source + ".pdf")).resolve()
        if not path.is_relative_to(root.resolve()) or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected PDF path or checksum for {source}")
        for page, pdf_page in enumerate(PdfReader(path).pages, 1):
            text = pdf_page.extract_text(extraction_mode="layout")
            plain = "".join(pdf_page.extract_text().split())
            for row in rows(text, scheme):
                # Layout extraction can omit wrapped title lines. Require the
                # entire row to agree with plain extraction before staging it.
                if "".join(row["source_row"].split()) not in plain:
                    continue
                result.append(dict(document=source, scheme=scheme, page=page,
                                   status="unverified", **row))
    output = ROOT / ".local/curriculum-preview.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(len(result), "candidate rows:", output)


if __name__ == "__main__":
    main()
