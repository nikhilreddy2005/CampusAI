"""Exact numbered-clause lookup for the research snapshot corpus."""
import re

MARKER = re.compile(r"(?<![A-Za-z0-9])R\s*\.?\s*(\d+)\s*\.\s*(\d+)(?!\d|\.\d)",re.I)

def requested_clauses(text):
    return {(int(m.group(1)),int(m.group(2))) for m in MARKER.finditer(text)}

def clause_candidates(request,candidates):
    wanted=requested_clauses(request.question) if request.mode=="research" else set()
    if not wanted:
        return candidates
    return [c for c in candidates if requested_clauses(c.text)&wanted]

def clause_excerpts(text,wanted):
    matches=list(MARKER.finditer(text))
    for i,m in enumerate(matches):
        key=(int(m.group(1)),int(m.group(2)))
        if key not in wanted:
            continue
        end=matches[i+1].start() if i+1<len(matches) else len(text)
        excerpt=text[m.start():end].strip()
        # Only contiguous evidence; never silently append another clause.
        if len(excerpt)>1600:
            boundary=excerpt.rfind(" ",0,1600)
            excerpt=excerpt[:boundary if boundary>0 else 1600].rstrip()
        if len(excerpt)>=20:
            yield excerpt


def research_page_parts(text):
    """Index contiguous numbered sections alongside ordinary page windows."""
    text=" ".join(text.split())
    yield from clause_excerpts(text,requested_clauses(text))
