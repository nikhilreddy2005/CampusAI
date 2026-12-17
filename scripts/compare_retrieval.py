"""Run four retrieval ablations with separate processes; report cold-start-inclusive timings."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("benchmark",type=Path)
    parser.add_argument("--mode",choices=["demo","verified","reference","research"],default="demo")
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    results={}
    for strategy in ("bm25","dense","hybrid","hybrid-rerank"):
        env={**os.environ,"CAMPUSAI_ENGINE":"hybrid","CAMPUSAI_RETRIEVAL":strategy}
        run=subprocess.run([sys.executable,"-m","campusai.cli","evaluate",str(args.benchmark),"--mode",args.mode],
            env=env,check=True,capture_output=True,text=True,encoding="utf-8")
        results[strategy]=json.loads(run.stdout)
    text=json.dumps(results,indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(text,encoding="utf-8")
    print(text)

if __name__=="__main__":
    main()
