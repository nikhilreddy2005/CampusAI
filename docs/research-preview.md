# Research preview

Use Python 3.11 or 3.12 from the active virtual environment. Run from the repository root after completing hybrid research setup.

```powershell
python -m pytest -q
python -m scripts.run_local --engine hybrid --corpus research
```

The research catalog covers two institutional PDF snapshots, 625 chunks in the original run and the observation date 2026-12-17. The Qwen2.5 3B model selects numbered quotations. It can still select a genuine quotation that fails to answer a question.

## Optional curriculum preview

```powershell
python -m scripts.audit_expansion
python -m scripts.preview_curriculum
```

The second command requires both pinned PDF copies from the first command. In Source library, select Research snapshots and the desired scheme. Only single-line rows that agree between two extraction modes are shown. The preview omits incomplete rows and does not establish programme eligibility. In the local run 19 rows from 2019 and 26 from 2024 passed the extraction checks. These are not independently verified. The elective circular, amendments and all remaining candidates are excluded from answer generation.

## Historical evaluation under the previous scoring rules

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

The offline full-text database at .local/review-pages.sqlite3 contains 12 distinct PDF hashes and 326 nonempty physical pages in the December 19 run. Two are the existing regulation snapshots. Ten are additional review sources including overlapping curricula, calendars, orders and MOOC lists. File count does not establish distinct policies. None of the ten feed answers. On 20 December 2026 the university [scheme page](https://ktu.edu.in/academics/scheme) listed both full-time schemes. The Amendments view for each showed “No Data Available”. This is inconclusive. The [notification page](https://ktu.edu.in/academics/notification) showed 14 notices including MOOC attachments 94-2024-KTU and 96-2024-KTU. The [rules page](https://ktu.edu.in/academics/norms-and-rules) showed no records. The regulation download could not be completed. Neither snapshot has been reconciled against a complete university order history.

The draft at data/private/bank-review-draft.json uses a manually selected topic-to-clause map and direct PDF text. It does not read predictions. Of 200 prompts, 154 have preliminary notes, one more has a candidate passage and 45 are unresolved. The 46 without notes have follow-up instructions. All 174 draft passage segments matched the catalog by document, digest, page, chunk and verbatim text. Check page continuations, table layout, exceptions and amendments. An unresolved item is not a negative example.

For an offline review, run `python -m scripts.review_form` after preparing the private snapshots and research catalog. Open `data/private/independent-review.html` locally. For the PDF links to work keep the research folder beside the HTML file. The page contains private source text, so keep the entire package out of version control. No suggested answers appear in it. Export recorded decisions before closing or refreshing the page. Resume in an empty form from a previous export. Check each original page in context. The form cannot confirm that someone actually read the evidence.

For manual JSON entry an independent reader should use only data/private/blind-review-200.json and the two original snapshots for historical evaluation. Use answerable with an answer and evidence entries containing chunk_id, document_id, version, page and exact quote, or unanswerable with a reason. Record reviewer and independent_review_attested only after review. The generator preserves an existing blind file. Validate the completed copy with CAMPUSAI_DB set to .local/research.sqlite3 and python -m scripts.validate_reviews followed by its path. No independent labels have been received.

The attribute checks reject several unsupported colour, delivery, format and monetary claims. Filtering saved responses yielded 19/19 natural, 12/12 challenge and 12/12 audit. This uses known examples and cannot measure new generations, retries or generalization. Collect new questions before further tuning.

## Additional source inventory

The [second screening run](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50523584123) sampled 24 of 25 PDF candidates successfully. Two were byte duplicates within the batch. The 22 additional hashes bring the inventory to 34 including the 12 local review documents. Different hashes can still be different editions of the same text. This screening does not establish the contents of every page. Use `python -m scripts.inspect_batch` to acquire the additional files locally, followed by `python -m scripts.review_corpus --include-batch`. The latter requires every pinned sample and can be slow for large syllabi. The app still uses only two research snapshots.

## New questions

Use `python -m scripts.benchmark_research_rag --suite holdout` and `python -m scripts.benchmark_research_rag --suite blind`. Add `--strategy bm25` for lexical retrieval with the same Qwen selector. Both suites use provisional labels and the same historical documents. No external reviewers participated.

| Local BM25 and Qwen 3B | Supported | Correct abstentions | Total |
| --- | --- | --- | --- |
| First 14 before focus changes | 8/8 | 2/6 | 10/14 |
| Same 14 after changes | 8/8 | 6/6 | 14/14 |
| Eight new questions after changes | 4/4 | 3/4 | 7/8 |

The 14-question set is now a regression suite. One response included a second, irrelevant citation on both runs. The eight-question set exposed a fee excerpt offered as evidence for UPI acceptance. No acceptance method was established. Do not infer overall accuracy from these samples. The previous benchmark credited a correct passage alongside unrelated quotations. Under stricter scoring the saved 14/14 result falls to 13/14.

## Strict evaluation

Every returned claim must match its quotation and the expected document. Where supplied, the clause, page, version and terms must agree within the same passage. A missed case fails the benchmark command. The hybrid CI job checks both holdout and blind. Treat both as regression suites.

During review, local BM25 with Qwen 3B scored 12/14 on holdout, 8/8 on blind and 3/8 on the first run of the provisional eight-question check suite. These measurements precede further attribute checks. Run `python -m scripts.benchmark_research_rag --suite check --strategy bm25` for comparison. All three suites have now informed development. Measure generalization on new questions with independent labels.

The hybrid launcher persists local vectors by corpus, API port and content fingerprint. Standalone benchmarks default to in-memory vectors. Refresh an older research catalog with `python -m scripts.setup_local --engine hybrid --corpus research --refresh-catalog` to apply new chunk boundaries.

## First prospective run

The [first prospective run](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50594454487) used the unchanged hybrid engine with Qwen 3B. The twelve questions and provisional labels were fixed before inference. They have different wording from the previous benchmarks and use the same two sources. This is a small internal evaluation without independent human labels.

| Measure | Result |
| --- | --- |
| Strict evidence matches | 5 of 6 |
| Correct abstentions | 3 of 6 |
| Overall | 8 of 12 |
| Median positive latency after first query | 6.75 seconds |

The auditing question returned a matching passage but failed the whole-response check. Unsupported questions about a named insurance provider, SMS tracking and exam hall opening time received answers. Preserve the first result when making future changes. These failures show why a green regression run cannot establish general accuracy.

Run `python -m scripts.benchmark_research_rag --suite prospective` to reproduce the evaluation. Its first run reported failures as a warning in GitHub. The standalone command exits with a failure status on any miss.

## Expanded review queue

Run `python -m scripts.academic_inventory` to build the local inventory and the 200-file queue at `data/private/academic-review-queue.json`. Each entry lists the source URL, a SHA-256 digest, a screening level and an unverified status. This command uses pinned metadata and does not download or index the PDF files.

The [first](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50597552219) and [second](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50598222457) sampling runs leave 276 distinct hashes. Twelve belong to the full-text review database, 250 others have text samples, and 14 remain at header level. The queue preserves the twelve, excludes header-only records and filters obvious programme mismatches. It prioritizes explicit scheme years and uses digest order for reproducibility. It spans multiple engineering branches and includes calendars. It is not a verified CSE policy collection.

Review the actual file, issuing authority, programme, branch, scheme, effective dates, amendments and supersession before any promotion. A different hash alone cannot establish a different policy. No independent reviewer has attested to the 200-question bank.
