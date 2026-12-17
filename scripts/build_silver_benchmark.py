"""Source-derived numeric cloze diagnostics, separate from the 200 natural-language drafts."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from campusai.catalog import load_chunks
from campusai.config import DB
from campusai.clauses import MARKER
from campusai.baseline import sentences

VALUE=re.compile(r"(?<![\w.])(?:\d+(?:\.\d+)?\s*%|\d+(?:\.\d+)?\s+(?:academic\s+)?(?:years?|semesters?|credits?|working\s+days?|days?|weeks?|hours?|marks?|points?|students?))(?!\w)",re.I)

def build(chunks,limit=200):
    # Keep the exact source fragment and location as the automatic label,
    # but write no verbatim source text to the public repository or CI logs.
    unique={}
    for c in sorted(chunks,key=lambda c:(c.document.scheme,c.page,c.ordinal)):
        if c.document.status!="research":
            continue
        for s in sentences(c.text):
            if not 35<=len(s)<=650:
                continue
            for m in VALUE.finditer(s):
                value=m.group(0)
                context=s[:m.start()]+"[BLANK]"+s[m.end():]
                # Avoid answers leaked by another occurrence in the question.
                if value.casefold() in context.casefold():
                    continue
                if len(context.split())<8 or "[BLANK]" not in context:
                    continue
                key=(c.document.key,context.casefold(),value.casefold())
                if key in unique:
                    continue
                label={"id":"silver-"+hashlib.sha256(repr(key).encode()).hexdigest()[:20],
                    "request":{"question":"In the fixed regulation copy, fill the blank: "+context,
                        "scheme":c.document.scheme,"as_of":"2026-12-17"},
                    "expected_documents":[c.document.id],"answer_contains":[value],
                    "annotation":{"status":"automatic-source-cloze; not human-reviewed",
                        "version":c.document.version,"physical_page":c.page,"chunk_id":c.id,
                        "evidence_sha256":hashlib.sha256(s.encode()).hexdigest()}}
                unique[key]=label
    # Deterministic round-robin scheme balance. No fabricated padding.
    groups={scheme:[r for r in unique.values() if r["request"]["scheme"]==scheme] for scheme in ("2019","2024")}
    out=[]
    while len(out)<limit and any(groups.values()):
        for scheme in groups:
            if groups[scheme] and len(out)<limit:
                out.append(groups[scheme].pop(0))
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,default=ROOT/"data/private/silver-benchmark.json")
    p.add_argument("--limit",type=int,default=200,choices=range(1,201))
    args=p.parse_args()
    rows=build(load_chunks(DB),args.limit)
    if not rows:
        raise SystemExit("No source-derived cases could be extracted")
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(rows,indent=2),encoding="utf-8")
    print(json.dumps({"requested":args.limit,"generated":len(rows),"human_reviewed":0,
        "by_scheme":{s:sum(r["request"]["scheme"]==s for r in rows) for s in ("2019","2024")}},indent=2))

if __name__=="__main__":
    main()
