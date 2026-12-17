# Local research run

From a cloned repository in PowerShell with Python 3.12 and Ollama installed:

    py -3.12 -m venv .venv
    $python = ".\.venv\Scripts\python.exe"
    & $python -m pip install -r requirements.txt
    & $python -m pytest -q
    & $python scripts/prepare_research.py
    $env:CAMPUSAI_DB = ".local/research.sqlite3"
    & $python -m campusai.cli ingest data/private/research/manifest.json
    ollama pull qwen2.5:1.5b
    & $python -m campusai.cli evaluate data/research/benchmark.json --mode research --generate
    & $python -m uvicorn campusai.api:app --host 127.0.0.1 --port 8000

Start Streamlit in another terminal from the repository root using the same virtual environment. Choose regulation research mode, the correct scheme, and observation date 2026-12-17. The research catalog is separate from the starter catalog. The script requires exact previously audited PDF hashes and fails closed on drift. It does not verify later amendments. No passwords, remote access or paid services are required. Laptop performance and model memory use have not been measured.
