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

## Measured clause-aware and UI runs
Real PDF run [50108495547](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50108495547), 19 cases: hybrid expected-answer substring matches 14/17 (82.35%, previously 9/17); answer/abstention decision 18/19 (94.74%); document-level citation precision 1.0; clause-marker hit 16/17; answer p95 2342.199 ms. BM25 extractive remained at 7/17 answer matches. All four retrieval strategies now have document Recall@5 and MRR 16/17, down from 17/17 due to strict marker filtering. The three failed hybrid positives are 2019-revaluation, 2024-activity and 2024-lateral. The 2019 copy uses R.6.19, which the earlier regex missed; support for that spelling is added, but not yet re-measured. The two 2024 misses need evidence-boundary/label review; no score is inferred.

[50108495599](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50108495599): all 196 candidate URLs screened: 177 HEAD successes, 14 PDF-header/hash checks (14 distinct sample hashes), 5 unavailable; zero verified for current policy. All 200 draft questions received retrieval suggestions, zero gold annotations. A separate 200-case automatically labeled source-cloze baseline obtained 96.5% substring matches and 97.5% answer/abstention correctness. These cloze cases contain source context and are easier than natural student questions; not equivalent to a human-annotated 200-question benchmark.

[50109353892](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50109353892): all four core platform jobs passed; Ubuntu 3.12 reported 31 passed and one warning. [50109353647](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50109353647): actual hybrid model synthetic benchmark and 31 tests passed. [50109353728](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50109353728): real local API, launcher, Streamlit HTTP health, catalog and demo interaction smoke test passed on hosted Ubuntu. No physical laptop installation or full browser visual test was performed.

## Release candidate security and quality verification
Core [50111639276](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50111639276) reported 39 passed, 1 warning (Ubuntu 3.12). Security [50111639149](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50111639149) reported 8 security regression tests passed and pip-audit reported no known vulnerabilities in installed core/UI packages at audit time. This does not include hybrid dependencies, Ollama or model files; the additional hybrid Python audit is configured in this commit. UI/launcher [50111639228](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50111639228) succeeded.

Real PDF [50111639238](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50111639238): 15/17 positive answer substring matches (88.24%), all 19 answer/abstention decisions correct, document citation precision 1.0, clause marker hits 17/17, p95 answer latency 2238.423 ms. The dotted 2019 revaluation clause now passes. The two R10.1 activity-point failures remain. Cross-checking two institutional copies confirms the expected values; see data/research/label-crosschecks.json. The source text suggests a possible truncation problem: the numbered rule spans multiple subitems. This commit adds contiguous clause-aware page chunks to preserve longer sections and filters redundant truncated evidence, without modifying benchmark labels. New runtime scores are not yet established.

## Clean Windows and hybrid audit follow-up
[50118408574](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50118408574) passed actual clean Windows-hosted lightweight setup and local_check execution: 40 tests passed during setup and again during local check, with one warning; all seven demo benchmark cases matched expected decisions. This is not target-laptop testing. Hybrid dependency job 154533729388 in [50118408676](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50118408676) failed strict audit because the installed torch 2.16.0+cpu vendor wheel version was not found on PyPI. This is an audit coverage error, not evidence of a vulnerability or a clean hybrid stack. The new audit script explicitly maps only Torch's CPU suffix to the upstream release, retains every installed distribution, and fails on unknown local versions, skipped dependencies or advisories. Upstream checks cannot certify vendor binaries or native libraries. Results of the revised audit and long-clause real-PDF evaluation are not yet observed.
