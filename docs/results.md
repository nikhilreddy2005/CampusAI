# Measured project results — 2026-12-17

Results below are from actual workflow logs, not predicted scores.

- Cross-platform core run [50102273270](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50102273270): Ubuntu 3.12 log reported 25 passed, 1 warning. All core workflow jobs succeeded.
- Revised synthetic hybrid run [50099598408](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50099598408): 7/7 correct answer/abstention decisions, 4/4 expected substring matches, citation document precision 1.0.
- Real PDF run [50102273276](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50102273276): two full academic regulation mirrors, 245 chunks, 19 cases (17 positives, 2 negatives).

| Real PDF metric | BM25 extractive | Hybrid + rerank + LLM |
|---|---:|---:|
| Expected substring matches (positive cases) | 7/17 (41.18%) | 9/17 (52.94%) |
| Answer/abstention decision correct | 13/19 (68.42%) | 13/19 (68.42%) |
| Document-level citation precision (answered cases) | 1.00 | 1.00 |
| Answer p95, hosted CPU | 31.034 ms | 3373.518 ms |

All four retrieval strategies scored document-level Recall@5 and MRR 1.0. This is a weak metric here because each scheme contains only one research document. It does not establish page or clause correctness. Six positives were abstained on and two other positive answers missed expected strings with the hybrid engine. Both negatives abstained. The benchmark is a small development set with imperfect substring labels, not independent university accuracy.

The new exact numbered-clause routing and clause-marker metrics are motivated by these observed limitations. They are not yet measured. Marker matching can match a cross-reference rather than the clause body and is a proxy, not human entailment. Real policy verification is separate.

## Acquisition
[Discovery run 50102273253](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50102273253) returned 196 distinct candidate PDF URLs, persisted in data/sources/discovered-2026-12-17.json. URLs are not unique document bytes, downloaded files, or verified university sources; some are unrelated academic materials. [Audit run 50102273299](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50102273299) acquired 7 readable PDFs, with 1 failed candidate (non-PDF response). The two main regulation mirrors remain research-only. The 200-question draft bank is not gold annotation. No full official amendment register has been established.

## Clause optimization verification
Core run https://github.com/nikhilreddy2005/CampusAI/actions/runs/50106211744 passed all four platform jobs (28 tests and one warning in Ubuntu 3.12). Actual-model smoke run https://github.com/nikhilreddy2005/CampusAI/actions/runs/50106211726 succeeded (28 tests; 7/7 synthetic answer/abstention decisions; 4/4 answer term matches). These runs did not exercise the 19-case real PDF evaluation. The real workflow now triggers on retrieval and generation changes; the clause marker parser accepts trailing punctuation without matching a longer numbered subclause. No new real accuracy is claimed until the new run finishes.
