# Automated validation

The core GitHub Actions workflow runs on main pushes, pull requests and manual dispatch. It tests Python 3.11 and 3.12 on standard Windows and Ubuntu runners using lightweight dependencies, runs syntax checks, tests, demo ingestion and extractive evaluation. It does not install an LLM or measure laptop performance. The separate manually triggered hybrid workflow downloads the actual embedding and reranking models and reports retrieval metrics. It does not invoke Ollama. No paid runners or cloud inference services are required.

Inspect the Actions tab for actual run conclusions. A workflow file is not evidence of a passing test. If the repository's integration cannot write workflows or trigger them, use the local test commands in docs/testing.md.
