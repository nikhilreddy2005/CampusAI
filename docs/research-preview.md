# Research preview

Use Python 3.11 or 3.12 from the active virtual environment. Run from the repository root after completing hybrid research setup.

```powershell
python -m pytest -q
python -m scripts.run_local --engine hybrid --corpus research
```

The research catalog covers two institutional PDF snapshots, 625 chunks and the observation date 2026-12-17. The Qwen2.5 3B model selects numbered quotations. It can still select a genuine quotation that fails to answer a question.

## Optional curriculum preview

```powershell
python -m scripts.audit_expansion
python -m scripts.preview_curriculum
```

The second command requires both pinned PDF copies from the first command. In Source library, select Research snapshots and the desired scheme. Only single-line rows that agree between two extraction modes are shown. The preview omits incomplete rows and does not establish programme eligibility. In the local run 19 rows from 2019 and 26 from 2024 passed the extraction checks. These are not independently verified. The elective circular, amendments and all remaining candidates are excluded from answer generation.

## Observed evaluation

Run `python -m scripts.benchmark_research_rag --suite natural`, then repeat with `challenge` and `audit`. Reports stay under .local. Check extra quotations even when the expected answer appears. Never publish logs containing raw text or user questions.

| Suite | Recorded live result | Interpretation |
| --- | --- | --- |
| Natural | 19/19 | Tuned regression set |
| Challenge | 12/12 | Tuned after 9/12 initially |
| Audit | 9/12 | Eight supported cases passed. Three unsupported requests received irrelevant text. |

The index-listing guard subsequently removed one unsupported quote in saved-response replay. A new live run is needed to assess retries. The separate model verifier reduced strict matches to 32/43 and remains experimental. No independent general accuracy estimate is available.

## Applicability

The [2022 transfer order](https://www.cet.ac.in/wp-content/uploads/2022/08/1925-2022-KTU.pdf) supersedes prior transfer provisions under II.2. Compare IV.3, IV.9 and IV.10 before using 2019 R9 excerpts. Timing and the one-college rule appear in both. IV.9 uses mandatory KEAM ranking language where the original wording is discretionary. The audit suite checks historical text only. Later amendments and official applicability remain unresolved. See the [partial register](../data/research/amendments.json).

## Separate evidence review

Run these commands after preparing the research snapshots and curated PDFs with matching hashes.

```powershell
python -m scripts.review_corpus
python -m scripts.review_bank
```

The offline full-text database at .local/review-pages.sqlite3 contains 12 distinct PDF hashes and 326 nonempty physical pages in the December 19 run. Two are the existing regulation snapshots. Ten are additional review sources including overlapping curricula, calendars, orders and MOOC lists. File count does not establish distinct policies. None of the ten feed answers. The [scheme](https://ktu.edu.in/academics/scheme), [notifications](https://ktu.edu.in/academics/notification) and [rules](https://ktu.edu.in/academics/norms-and-rules) pages yielded no usable records in this session. That does not establish the absence of amendments.

The draft at data/private/bank-review-draft.json uses a manually selected topic-to-clause map and direct PDF text. It does not read predictions. Of 200 prompts, 60 have preliminary notes, 81 more have candidate passages and 59 are unresolved. Check page continuations, table layout, exceptions and amendments. An unresolved item is not a negative example.

An independent reader should use only data/private/blind-review-200.json and the two original snapshots for historical evaluation. Use answerable with an answer and evidence entries containing chunk_id, document_id, version, page and exact quote, or unanswerable with a reason. Record reviewer and independent_review_attested only after review. The generator preserves an existing blind file. Validate the completed copy with CAMPUSAI_DB set to .local/research.sqlite3 and python -m scripts.validate_reviews followed by its path. No independent labels have been received.

The attribute checks reject several unsupported colour, delivery, format and monetary claims. Filtering saved responses yielded 19/19 natural, 12/12 challenge and 12/12 audit. This uses known examples and cannot measure new generations, retries or generalization. Collect new questions before further tuning.
