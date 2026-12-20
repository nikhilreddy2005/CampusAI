# CampusAI
Local-first university academic intelligence assistant using retrieval-augmented generation (RAG). Initial target: KTU B.Tech CSE, 2019/2024 schemes. Not an official university service.

**Zero paid API requirement.** The demo corpus is entirely fictional; never use it for real academic decisions. Real documents must be obtained and reviewed separately.

## Portfolio demo

[Three-minute walkthrough and reproducible evaluation](docs/portfolio.md) | [Research results and limitations](docs/research-preview.md)

On Windows, double-click **CampusAI.cmd** for the fictional starter. First setup installs dependencies. For the hybrid research demo, prepare Ollama and the research catalog as described in the walkthrough, then run `.\CampusAI.cmd research` from PowerShell.

| First run on twelve new questions | Result |
| --- | --- |
| Strict evidence matches | 5/6 |
| Correct abstentions | 3/6 |
| Overall | 8/12 |

The two historical regulation copies are separate from the 200-file review queue. The first run used provisional labels. Current policy and independent answer review remain open.

## Quick launch (Windows)
With Git and Python 3.11/3.12 installed:
```powershell
git clone --branch review/campusai-dec19 https://github.com/nikhilreddy2005/CampusAI.git
cd CampusAI
python scripts/setup_local.py --engine extractive
.\.venv\Scripts\python.exe scripts/run_local.py --engine extractive
```
This lightweight option installs the UI and core dependencies, runs tests, prepares a separate starter catalog, and starts both local services. It returns exact excerpts without an LLM. For the full hybrid RAG stack, install Ollama and use `--engine hybrid` for both commands. For the audited real regulation copies add `--corpus research` to both setup and launch. Ctrl+C stops only the services started by the launcher. No existing private catalog is overwritten. See [local setup](docs/local-launch.md).

## Windows manual quick start
Install Python 3.11 or 3.12, Git and Ollama from their official sites. From PowerShell:
```powershell
git clone --branch review/campusai-dec19 https://github.com/nikhilreddy2005/CampusAI.git
cd CampusAI
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
ollama pull qwen2.5:3b
.\.venv\Scripts\python.exe -m campusai.cli ingest data/starter-manifest.json
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn campusai.api:app --host 127.0.0.1 --port 8000
```
In another PowerShell terminal, from the project directory:
```powershell
.\.venv\Scripts\python.exe -m streamlit run ui.py --server.address 127.0.0.1
```
Choose synthetic demo mode, 2024 scheme, as-of date 2026-12-17, and ask "When does the simulated course registration window close?" Start Ollama if it is not running. Initial model downloads require internet and disk space. Linux/macOS: use python3.12 and .venv/bin/python instead.

## Pipeline
PDF/TXT/Markdown → page-aware chunks → SQLite catalog → BGE embeddings → Qdrant local vector index + BM25 → reciprocal rank fusion → optional cross-encoder reranking → Ollama → exact quote and citation checks → answer or abstention.

## Evaluation
```powershell
.\.venv\Scripts\python.exe -m campusai.cli evaluate data/demo/benchmark.json --mode demo
.\.venv\Scripts\python.exe -m campusai.cli evaluate data/demo/benchmark.json --mode demo --generate
```
See docs/architecture.md and docs/data.md for configuration, data governance and limitations. Unit tests and synthetic fixtures are not substitutes for real-domain evaluation. No accuracy claims are made before measuring them.

## Automated tests and research experiments
[CI runs](https://github.com/nikhilreddy2005/CampusAI/actions) • [Testing guide](docs/testing.md) • [CI results and limits](docs/ci.md) • [Candidate academic sources](docs/source-catalog.md)

Set CAMPUSAI_RETRIEVAL to bm25, dense, hybrid or hybrid-rerank (default) to select a retrieval ablation. To compare all four on the same benchmark after ingestion:

    python scripts/compare_retrieval.py data/demo/benchmark.json --mode demo

For a lightweight no-model baseline use CAMPUSAI_ENGINE=extractive with requirements-core.txt. For full generation use hybrid and start Ollama. See docs/testing.md. The demo is fictional and current evaluation is not representative of real university accuracy.

## Public-source reference pilot
The starter manifest includes dated paraphrases of two university portal pages, isolated in reference mode. Choose the reference corpus and as-of date 2026-12-17. Try asking about the student profile, registered courses or grade-sheet downloads. This is a limited source snapshot, not a verified academic regulation corpus. The app's verified mode intentionally abstains until real, reviewed files are imported. See [reference dataset limitations](data/reference/README.md) and [regulation review](docs/regulation-review.md).

Latest hybrid answering policy is extractive evidence selection: the local LLM selects validated evidence IDs; displayed answers are source excerpts, not generated paraphrases. This conservative policy trades fluency and coverage for reduced unsupported content. See the actual test runs before making performance claims.

## Project evaluation and scope
[Measured results](docs/results.md) · [Corpus governance](docs/corpus-review.md) · [Amendment review](docs/regulation-review.md)

CampusAI is an academic document research prototype, not an authoritative eligibility checker. The current verified corpus is not populated; source screening, draft evidence suggestions and automatically labeled diagnostics do not establish an independently verified 200-question benchmark. The local UI exposes those distinctions explicitly.

## Release readiness
See [measured results](docs/results.md), [release checklist](docs/release-checklist.md), and [security policy](SECURITY.md). Current scope is a local research prototype. The official amendment register, larger verified corpus and independently reviewed 200-question benchmark are outstanding; do not use the prototype as an official academic eligibility checker.

See [research preview](docs/research-preview.md) for the optional curriculum view, benchmark commands and amendment limitations.
