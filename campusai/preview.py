"""Display-only navigation for long, numbered source excerpts."""
import re
from html import escape


def reading_view(question, quote):
    """Return a source locator and escaped display text with emphasized quantities."""
    excerpt = focused_excerpt(question, quote)
    locator = ""
    clause = re.match(r"^\s*R\s*\.?\s*(\d+)\s*\.\s*(\d+)(?![\d.])", quote)
    if clause:
        locator = f"R{clause[1]}.{clause[2]}"
        if excerpt != quote:
            marker = re.match(r"([ivx]+)\.\s+", excerpt)
            if marker:
                locator += f" ({marker[1]})"
                excerpt = excerpt[marker.end():]
    quantity = r"\b\d+(?:\.\d+)?(?:%|\s+(?:activity\s+)?(?:points?|credits?|days?|weeks?|months?|years?|semesters?|students?)\b)"
    body = re.sub(quantity, r"<strong>\g<0></strong>", escape(excerpt), flags=re.I)
    return locator, body


def focused_excerpt(question, quote):
    """Return a contiguous subclause only for an unambiguous phrase match."""
    markers = list(re.finditer(r"(?<!\S)(?:i{1,3}|iv|v|vi{1,3}|ix|x)\.\s+", quote))
    if len(markers) < 2 or not markers[0].group().startswith("i."):
        return quote
    parts = [quote[m.start():n.start() if n else None].strip()
             for m, n in zip(markers, markers[1:] + [None])]
    # Only narrow by an explicit compound in the question. Ordinary shared
    # phrases can occur in a general introduction before the actual rule.
    query = re.findall(r"\b([a-z]{3,})[-‐‑]([a-z]{3,})\b", question.casefold())
    if not query:
        return quote
    hits = set()
    for a, b in query:
        pattern = rf"\b{a}[\s‐‑-]+{b}\b"
        found = {i for i, part in enumerate(parts) if re.search(pattern, part, re.I)}
        if len(found) != 1:
            return quote
        hits.update(found)
    if len(hits) != 1:
        return quote
    best = parts[hits.pop()]
    return best if best.endswith((".", "!", "?")) else quote
