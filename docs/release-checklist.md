# CampusAI — research preview readiness

Scope: local academic document research prototype for KTU B.Tech 2019/2024, with zero paid inference API requirement. A verified-current-policy university assistant is a separate, unfinished goal.

## Observed gates

| Gate | Evidence | Status |
| --- | --- | --- |
| Core cross-platform tests | [50120503775](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50120503775), 42 tests in Ubuntu 3.12 | Passed before latest dependency change |
| Full synthetic hybrid runtime | [50118408675](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50118408675) | Passed |
| Fixed real-PDF development benchmark | [50118408611](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50118408611), 17/17 positive term checks and 19/19 answer/abstention decisions | Passed for this small tuned dataset |
| API, UI, launcher integration | [50111639228](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50111639228) | Passed on hosted Ubuntu |
| Clean Windows setup | [50118408574](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50118408574), 40 tests during setup and local check | Passed on hosted Windows |
| Core/UI security tests and audit | [50120503859](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50120503859), core/UI job | Passed |
| Full hybrid Python dependency audit | [50121659123](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50121659123), setuptools 84.2.1; strict audit | Passed for installed Python distributions |
| Windows laptop | Python 3.11.9, local Ollama, hybrid research and Streamlit exercised | See [research preview](research-preview.md) for limitations |
| Verified current regulation and amendment coverage | Official register unavailable | Not complete |
| Independent natural-language gold annotations | 200 draft evidence queues, 0 independent approvals | Not complete |

The source-derived 200-question cloze diagnostic is not an independent student-question benchmark. The 196 screened URLs are not 196 authenticated documents. No stable release tag or claim of official academic accuracy is authorized by these results.

## Next acceptance decisions

Run all relevant checks against the new dependency constraints. For a local research preview, confirm the security audit and target installation, preserve all trust-mode warnings and record remaining risks. For the full verified university assistant, obtain official versions, a complete amendment register, and independent review; verified mode must remain empty until then. See SECURITY.md and docs/independent-review.md.

## Physical Windows laptop acceptance

From the repository directory, with Python 3.11 or 3.12 and Git installed, run:

    git pull --ff-only
    python scripts/setup_local.py --engine extractive
    .\.venv\Scripts\python.exe scripts/local_check.py --engine extractive
    .\.venv\Scripts\python.exe scripts/run_local.py --engine extractive

Choose Fictional demonstration mode, 2024, 17 December 2026, and use the example question. Check the answer and cited source, then stop the launcher with Ctrl+C. No credentials are needed. The generated local-check report is not automatically uploaded. For actual AI evaluation use the hybrid/research options in README after installing Ollama; first downloads require internet and sufficient disk/RAM. Hosted runner success does not establish this laptop's speed or compatibility.

## Natural-language readiness check
The 100% development score was measured with explicit clause cues. The new natural-question stress test removes those cues and retains the same underlying labels. This is a robustness check, not independent gold data. Review its actual results separately before making claims about ordinary student questions. The corrected hybrid dependency audit [50121659123](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50121659123) passed both jobs; strict hybrid audit reported no known vulnerabilities. Native libraries, Ollama and model binaries remain outside its scope.

## Natural-question quality gate
Actual run 50122103949 measured only 7/17 positive answer term matches and 10/19 answer/abstention decisions on paraphrased natural questions, despite full clause-cued success. The research preview must explicitly document that gap. The next evidence-selection implementation is now in the repository; results are not yet observed. Do not use the 100% clause-cued result as a general product accuracy claim.
