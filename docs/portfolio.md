# Demonstrating CampusAI

CampusAI retrieves KTU B.Tech academic evidence from local documents. It has a small fictional demo for explaining the pipeline and a research mode for exploring two historical regulation copies. Neither mode determines current student eligibility.

## Before the presentation

Use Python 3.11 or 3.12. From the project root in PowerShell, run the starter setup once with internet access.

```powershell
python scripts/setup_local.py --engine extractive
.\CampusAI.cmd
```

The launcher opens the browser when both local services are ready. It uses ports 8000 and 8501. Keep the terminal open. Press Ctrl+C to stop both services. For different ports use the Python launcher directly.

```powershell
.\.venv\Scripts\python.exe scripts/run_local.py --engine extractive --api-port 8010 --ui-port 8510
```

## Three-minute walkthrough

1. Start with Demo, scheme 2024 and semester Unspecified. Click **Latest demo deadline**, then **Search evidence**. Open Source 1 and point out 15 January 2027, version 2 and the verbatim quote.
2. Click **Earlier demo deadline** and search again. The same question now returns 10 January 2026 from version 1. Explain how the observation date changes which evidence is eligible.
3. Click **Missing fee** and search. The source mentions registration but gives no price. Show the abstention and inspect Response details.
4. Open **Evaluation**. Explain why a genuine excerpt can still be irrelevant. The first new-question run scored 8/12, including three unsupported questions that received answers.
5. Export the session if useful. The JSON includes questions and source text. Clear history before switching presenters.

## Full local RAG

Install Ollama and start its local service. The commands below install the hybrid dependencies and prepare the two pinned research documents. Run setup only when needed. This uses the same virtual environment as the starter.

```powershell
python scripts/setup_local.py --engine hybrid --corpus research
.\CampusAI.cmd research
```

Use Research snapshots, scheme 2024, date 17 December 2026. Select **Activity points**, search, and compare the matching subsection with the complete source on page 42. The historical reference distinguishes lateral entry from regular admission. Inspect the 90-point total and 30-point group minimum. Switch to scheme 2019 and try **Minor registration**.

Run one search before presenting to load the models. Allow network access for first-time downloads. If Ollama, the mirrors or model downloads are unavailable, use the prepared fictional demo and identify it as extractive.

## How the research pipeline works

- SQLite stores text, scheme, version, date and page metadata. Filters narrow the eligible documents.
- BM25 matches words. BGE embeddings and Qdrant find semantic matches. The hybrid engine combines rankings and reranks candidates.
- Local Qwen selects evidence identifiers. The service validates quotations and returns cited passages or abstains.
- A quote can match the document and still miss the question. The evaluation checks document, page, clause, expected terms and extra evidence where labels are present.

## Reproduce the evaluation

After hybrid setup and with Ollama running, use the project interpreter.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m scripts.benchmark_research_rag --suite prospective
```

The benchmark returns a nonzero exit status on any miss. Review the local JSONL report before interpreting the score. The [first run](https://github.com/nikhilreddy2005/CampusAI/actions/runs/50594454487) used provisional labels. The [research notes](research-preview.md) distinguish development results from first-run performance and describe the separate 200-file review queue.

## Portfolio description

Built a local RAG assistant with FastAPI, Streamlit, SQLite, Qdrant and Ollama. Combined lexical and semantic retrieval with reranking, date filtering, source citations and abstention. Evaluated on two historical KTU regulation snapshots and documented errors on previously unseen questions.
