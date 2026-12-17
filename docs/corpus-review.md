# Candidate corpus and benchmark review

The machine-readable inventory in data/sources/candidates.json contains 15 source links: five official portal/PDF entries and ten institutional reference copies/directories. This is discovery, not verification. Some directory links are JavaScript-only and the MEA curriculum PDF links could not be opened in the research interface. The 2019 regulation mirror exposed text, but its visual screenshot was unavailable; current amendments and official original URL remain unconfirmed.

Fetch official PDF candidates locally with:

    python scripts/fetch_candidates.py

Optionally include institutional reference copies:

    python scripts/fetch_candidates.py --include-mirrors

The downloader uses a curated allowlist, refuses redirects, enforces a size cap, validates the PDF header and records SHA-256. Network failures are recorded in inventory.json; no PDFs are committed. Only official-origin documents with reviewed applicability and checksums can enter the verified manifest under the current policy. Mirrors are cross-check material only.

Copy the review template to a private manifest directory; replace placeholders after obtaining the official original. Check issue/order number, publication date, effective date, cohort, branch, semester, amendments, supersession, and extraction quality. Dates and official URLs must not be invented. Set verified status only after reviewing the exact bytes. The template is deliberately not ingestible until required fields are completed.

The 46 draft questions in data/sources/question-drafts.json are prompts for annotation, not ground truth. Select a historical as-of date, record document id/version/page, write a human-checked gold answer and abstention label, and only then convert to the evaluation CLI format. Do not report real accuracy before this review. Split by document family to avoid leakage.

## Current state
15 candidate links identified, 8 PDF download candidates, 7 directory/portal entries. No claim of 15 downloaded or verified documents. No real benchmark answers asserted.

## Expansion toward 200 documents and questions
Added seven direct PDF candidate URLs and sixteen public institutional discovery pages. A bounded single-hop discovery job collects at most 200 distinct candidate URLs, not verified or unique document contents. It records failures and excludes external hosts. The 200-question draft bank covers 100 academic topics across both schemes; it requires gold evidence and current-applicability annotation. Do not combine its count with the 19-question research benchmark or report draft questions as evaluated. Source discovery is a manual-review queue, not permission to redistribute PDFs.
