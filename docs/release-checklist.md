# CampusAI 0.3 — release candidate checklist

Scope: local, zero-paid-API, source-cited academic document research prototype for KTU B.Tech 2019/2024. The official current-policy assistant and 200 verified documents / 200 independently reviewed answers are explicit outstanding goals, not part of a claimed completed release.

Observed checks:
- Cross-platform core CI and actual-model synthetic benchmark passed (31 tests at commit 4251e7b).
- Real PDF ingestion, retrieval comparison and hybrid evaluation passed as executions; quality remains 14/17 expected substrings, with three failures.
- Local launcher/API/Streamlit interaction smoke passed on hosted Ubuntu.
- 196 candidate URLs screened; 14 sampled distinct PDF hashes; 200 drafts mapped to evidence; 200 separate silver cloze cases generated and evaluated.

Release candidate gates:
- Run current code core, model, real PDF and security workflows; investigate failures and dependency findings.
- Test a clean local launch on target Windows laptop, record model RAM and latency; do not infer hardware performance from hosted runner.
- Retain clear research/reference/demo labels and verified-mode abstention.
- Document setup, known limitations, data provenance and measured results.
- Verify current official regulations/amendments, review source/page-level gold and collect the larger corpus before representing the full academic assistant as complete.

No final stable tag is created by this preparation commit. A scoped research preview can be used once its gates pass, while official verification remains outstanding. No claim of exhaustive security or independent gold accuracy.

## Gate evidence update
Core 39 tests, security 8 tests, core/UI dependency audit and hosted UI smoke passed. Real PDF benchmark 15/17 answer matches and 19/19 answer/abstention decisions. Remaining: new long-clause patch regression results, full hybrid dependency audit, physical laptop run, exhaustive authoritative amendments and independently reviewed natural-language annotations. No stable release tag created.

## Windows and audit update
Clean hosted Windows extractive setup and runtime checks passed (40 tests). Strict hybrid audit failed on the unrecognized Torch CPU package identifier; corrected upstream release audit is configured, not yet validated. A structural independent review validator and blank template are now available; actual independent annotations remain zero. The target laptop and official amendment register are external release gates. Do not claim a completed verified-policy release.
