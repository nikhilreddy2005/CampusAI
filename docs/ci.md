# Automated validation

The core GitHub Actions workflow runs on main pushes, pull requests and manual dispatch. It tests Python 3.11 and 3.12 on standard Windows and Ubuntu runners using lightweight dependencies, runs syntax checks, tests, demo ingestion and extractive evaluation. It does not install an LLM or measure laptop performance. The separate manually triggered hybrid workflow downloads the actual embedding and reranking models and reports retrieval metrics. It does not invoke Ollama. No paid runners or cloud inference services are required.

Inspect the Actions tab for actual run conclusions. A workflow file is not evidence of a passing test. If the repository's integration cannot write workflows or trigger them, use the local test commands in docs/testing.md.

## First observed run (2026-12-17)
Commit acec70d, run https://github.com/nikhilreddy2005/CampusAI/actions/runs/50097012129: all four core matrix jobs succeeded. Ubuntu/Python 3.12 log: 10 tests passed, 1 warning. Demo extractive Recall@5=1.0, MRR=1.0, abstention correctness=1.0 (7 questions), answer substring match=1.0 (4 positive cases), citation document precision=1.0. These are tiny synthetic smoke-test results only; no real-domain or hybrid score is implied.

The hybrid workflow now also runs on relevant main pushes and performs four retrieval ablations followed by local CPU Ollama generation on synthetic inputs. The Docker image uses a mutable latest tag; record the digest and dependency versions for reproducible published experiments. Generation metrics are reported, not enforced as an accuracy gate. Workflow success alone is not evidence of correct answers.

Second core run https://github.com/nikhilreddy2005/CampusAI/actions/runs/50097839946 completed successfully. The first real-model run https://github.com/nikhilreddy2005/CampusAI/actions/runs/50097839816 was still in progress at the time of this update; no hybrid results claimed.

## First actual model run
Run https://github.com/nikhilreddy2005/CampusAI/actions/runs/50097839816 succeeded; 12 unit tests passed and all four retrieval architectures had Recall@5 and MRR of 1.0 on four synthetic positive cases. Negative empty retrieval: BM25 2/3; dense, hybrid and reranked hybrid 1/3. The original Qwen generation had only 1/4 expected substring matches, 5/7 correct abstention decisions and mean citation-document precision 2/3. It incorrectly answered two unanswerable cases. p95 answer latency 8.914 s on that runner. These measured failures motivated an evidence-only redesign, with original-question gating and validated integer IDs instead of free-text claims. New measurements are required; do not assume the redesign improves all cases. Third core run https://github.com/nikhilreddy2005/CampusAI/actions/runs/50098538589 succeeded.

## Revised evidence selector runtime status
Commit a1d17ef: core run https://github.com/nikhilreddy2005/CampusAI/actions/runs/50099598845 completed successfully. Hybrid run https://github.com/nikhilreddy2005/CampusAI/actions/runs/50099598408 had passed dependency installation, unit tests, ingestion and actual retrieval ablations at last inspection, but Ollama evaluation was still running. Revised end-to-end quality has not yet been established.

## Revised runtime results (verified logs)
Hybrid run https://github.com/nikhilreddy2005/CampusAI/actions/runs/50099598408 completed successfully. All seven synthetic cases had correct abstention decisions (previously 5/7), four of four positive cases matched answer terms (previously 1/4), citation document precision 1.0 (previously 0.667), and Recall@5/MRR 1.0. Answer p50 1490.594 ms and p95 4228.747 ms on the hosted CPU runner. Negative retrieval empty rate remains 1/3; the evidence gate rejected irrelevant retrieved passages. This is development-set evidence, not independent held-out performance.
