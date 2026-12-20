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
    if answer.status != "answered" or not answer.claims:
        return False
    label = case.get("annotation") or {}
    primary = False
    for claim in answer.claims:
        cite = claim.citation
        if cite.document_id not in expected or claim.text != cite.quote:
            return False
        if label.get("version") and cite.version != label["version"]:
            return False
        if supports(case, claim):
            primary = True
            continue
        # Secondary evidence can never replace the primary answer. A page
        # continuation may omit its heading, so require the complete sentence.
        if not any(cite.page == item["physical_page"] and item["sentence"]
                   and item["sentence"] in cite.quote
                   and (not requested_clauses(cite.quote) or any(
                       item["sentence"] in span for span in clause_excerpts(
                           cite.quote, requested_clauses(item["clause"]))))
                   for item in label.get("corroboration", [])):
            return False
    return primary
