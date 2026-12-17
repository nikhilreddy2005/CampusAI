"""Explicit local installation. Never requests credentials or installs OS software."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import venv

ROOT=Path(__file__).resolve().parents[1]
def run(args,env=None):
    subprocess.run([str(x) for x in args],cwd=ROOT,env=env,check=True)
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--engine",choices=["extractive","hybrid"],default="extractive")
    p.add_argument("--corpus",choices=["starter","research"],default="starter")
    p.add_argument("--refresh-catalog",action="store_true",help="Replace only the named starter/research catalog")
    args=p.parse_args()
    if sys.version_info[:2] not in {(3,11),(3,12)}:
        p.error("Use Python 3.11 or 3.12")
    if args.engine=="hybrid" and not shutil.which("ollama"):
        p.error("Install Ollama from its official site and ensure ollama is on PATH")
    envdir=ROOT/".venv"
    if not envdir.exists():
        venv.EnvBuilder(with_pip=True).create(envdir)
    python=envdir/("Scripts/python.exe" if os.name=="nt" else "bin/python")
    if not python.is_file():
        p.error("Existing .venv is incomplete; repair it or remove it yourself")
    req="requirements.txt" if args.engine=="hybrid" else "requirements-ui.txt"
    run([python,"-m","pip","install","-r",req])
    run([python,"-m","pip","check"])
    run([python,"-m","pytest","-q"])
    env={**os.environ,"CAMPUSAI_DB":str(ROOT/".local"/(args.corpus+".sqlite3")),"CAMPUSAI_ENGINE":args.engine}
    if not Path(env["CAMPUSAI_DB"]).exists() or args.refresh_catalog:
        manifest="data/starter-manifest.json"
        if args.corpus=="research":
            run([python,"scripts/prepare_research.py"],env)
            manifest="data/private/research/manifest.json"
        run([python,"-m","campusai.cli","ingest",manifest],env)
    else:
        print("Preserving existing named catalog. Use --refresh-catalog for a deliberate replacement.")
    if args.engine=="hybrid":
        run(["ollama","pull",os.getenv("CAMPUSAI_LLM","qwen2.5:1.5b")])
    print(f"Setup complete. Run {python} scripts/run_local.py --engine {args.engine} --corpus {args.corpus}")

if __name__=="__main__":
    main()
