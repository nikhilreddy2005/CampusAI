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

## Screening and annotation follow-up
The official scheme portal at https://ktu.edu.in/academics/scheme requires JavaScript and the available web view did not expose the amendment register. The 2019 GEC institutional copy was text-accessible; an additional 2024 institutional/student-assist mirror (https://sac.ksucet.in/docs/ktu-academic-regulations.pdf) was text-accessible. Attempts to render the PDF pages failed; these are source-discovery leads, not proof of current legal applicability. Do not promote mirrors automatically.

The screening job checks all discovered links against the curated hosts, attempts HEAD requests for most and bounded PDF-header/hash checks for two per host; inaccessible links remain recorded, not bypassed. It does not authenticate content or prove current applicability. The annotation job runs all 200 original drafts against the checksum-pinned PDF research corpus and outputs page/chunk/version evidence suggestions without gold answers. A distinct source-derived numeric-cloze diagnostic creates up to 200 automatically labeled items from real text and evaluates a model-free baseline. These labels are useful for debugging but are not independent human-reviewed academic questions, and the generated count is not assumed. Raw PDF text and cloze questions are not published; metadata-only review queues are temporary workflow artifacts. The official amendment register and reviewed natural-language gold answers remain necessary for a verified current-policy corpus.
