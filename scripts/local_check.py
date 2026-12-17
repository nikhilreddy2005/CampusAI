"""Run local runtime checks without collecting device identifiers or uploading data."""
import argparse
import json
import os
import platform
import subprocess
import sys
from pathlib import Path
from urllib.request import urlopen

ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--engine",choices=["extractive","hybrid"],default="extractive")
    p.add_argument("--corpus",choices=["starter","research"],default="starter")
    args=p.parse_args()
    db=ROOT/".local"/(args.corpus+".sqlite3")
    if not db.is_file():
        p.error("Run setup_local.py for this corpus first")
    env={**os.environ,"CAMPUSAI_DB":str(db),"CAMPUSAI_ENGINE":args.engine}
    subprocess.run([sys.executable,"-m","pytest","-q"],cwd=ROOT,env=env,check=True)
    bench,mode=("data/research/benchmark.json","research") if args.corpus=="research" else ("data/demo/benchmark.json","demo")
    result=subprocess.run([sys.executable,"-m","campusai.cli","evaluate",bench,"--mode",mode,"--generate"],cwd=ROOT,env=env,check=True,capture_output=True,text=True,encoding="utf-8")
    metrics=json.loads(result.stdout)
    report={"os":platform.system(),"python":platform.python_version(),"engine":args.engine,"corpus":args.corpus,
        "tests":"passed","evaluation_count":metrics["count"],"metrics":metrics["summary"]}
    out=ROOT/".local/local-check.json"
    out.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report,indent=2))
    print("Local report: "+str(out)+" (not uploaded)")
if __name__=="__main__":
    main()
