"""Strict single-passage benchmark checks, independent of the generator."""
import re
from .clauses import MARKER, clause_excerpts, requested_clauses


def contains_terms(text, terms):
    body = " ".join(MARKER.sub("", text).casefold().split())
    return all(re.search(r"(?<!\w)" + re.escape(" ".join(t.casefold().split())) + r"(?!\w)", body)
               for t in terms)


def supports(case, claim):
    label = case.get("annotation") or {}
    target = requested_clauses(label.get("clause") or "")
    citation = claim.citation
    page = label.get("physical_page_candidate") or label.get("physical_page")
    if page is not None and citation.page != page:
        return False
    if label.get("version") and citation.version != label["version"]:
        return False
    spans = clause_excerpts(citation.quote, target) if target else [citation.quote]
    return any(contains_terms(span, case.get("answer_contains", [])) for span in spans)


def matches(case, answer):
    expected = case["expected_documents"]
    if not expected:
        return answer.status == "abstained" and not answer.claims
    return (answer.status == "answered" and bool(answer.claims)
            and all(c.citation.document_id in expected and c.text == c.citation.quote
                    and supports(case, c) for c in answer.claims))
