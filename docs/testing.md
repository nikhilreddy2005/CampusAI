# Model-free smoke test

A lightweight extractive baseline is available for development and comparison. It runs without Torch, model downloads, Qdrant or Ollama, but returns source excerpts rather than synthesized answers. It is not a replacement for hybrid RAG.

Install requirements-core.txt, ingest the synthetic manifest, then set CAMPUSAI_ENGINE=extractive before starting the API or evaluation CLI. PowerShell example:

    python -m pip install -r requirements-core.txt
    python -m campusai.cli ingest data/demo/manifest.json
    python -m pytest -q
    $env:CAMPUSAI_ENGINE = "extractive"
    python -m campusai.cli evaluate data/demo/benchmark.json --mode demo --generate
    python -m uvicorn campusai.api:app --host 127.0.0.1 --port 8000

The full hybrid engine remains the default; unset CAMPUSAI_ENGINE to restore it. Install requirements.txt and start Ollama for the full stack. Exact quote retrieval is not a guarantee of relevance or correct applicability. The synthetic benchmark is very small and should not be used to report production accuracy.
