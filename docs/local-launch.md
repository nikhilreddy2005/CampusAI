# Local launch and UI

Use the setup and run commands in README. The starter option contains synthetic and dated reference notes. The research option reacquires two exact audited regulation PDF mirrors into ignored local storage and fails on checksum changes. Each uses a separate named SQLite catalog. Setup preserves existing catalogs unless --refresh-catalog is explicitly given. For independently reviewed official sources use the manual ingestion workflow, not the starter/research launcher.

The extractive engine installs lightweight UI/core dependencies and requires no model. The hybrid engine needs a working Ollama installation and downloads model weights; local hardware requirements and performance still need target-machine testing. Setup performs pip check and pytest before launching. It does not install system packages, request remote access or alter unrelated files.

The launcher checks local ports and starts only its own API and Streamlit processes. Ctrl+C terminates only those children. Both services bind 127.0.0.1. Use --api-port and --ui-port if needed. Do not expose to the public internet.

The UI includes trust-mode/date/scheme filters, index health, a source catalog, sample questions, session-local answer history and JSON export. Questions remain independent. No model receives previous user questions. Source excerpts are rendered as plain text. Users may export their own session; do not include personal or private questions in shared exports.

The UI workflow runs actual local HTTP smoke checks and a Streamlit interaction test. A passing workflow is evidence of that fixture, not a guarantee of compatibility with all systems. The new workflow has not yet run at the time of this commit.

## Target laptop check
After setup, run the same virtual environment with scripts/local_check.py --engine extractive (or --engine hybrid --corpus research after setting up that configuration). This runs pytest and the relevant benchmark and writes only OS family, Python version, engine, corpus, and metrics to .local/local-check.json. It does not transmit the report or collect identifiers. Start run_local.py separately for interactive UI validation. A new Windows-hosted clean setup workflow exercises the installer and local check, but hosted Windows is not the user's physical laptop.
