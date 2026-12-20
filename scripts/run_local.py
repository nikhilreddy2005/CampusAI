"""Start two loopback services and clean up only their child processes."""
import argparse
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import urllib.request
import webbrowser

ROOT=Path(__file__).resolve().parents[1]
def port_free(port):
    with socket.socket() as s:
        try:
            s.bind(("127.0.0.1",port))
            return True
        except OSError:
            return False

def ready(url,process,timeout=45):
    until=time.monotonic()+timeout
    while time.monotonic()<until:
        if process.poll() is not None:
            raise RuntimeError(f"Service exited with code {process.returncode}")
        try:
            with urllib.request.urlopen(url,timeout=2) as r:
                if r.status==200:
                    return
        except OSError:
            time.sleep(.4)
    raise RuntimeError(f"Service not ready: {url}")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--engine",choices=["extractive","hybrid"],default="extractive")
    p.add_argument("--corpus",choices=["starter","research"],default="starter")
    p.add_argument("--api-port",type=int,default=8000)
    p.add_argument("--ui-port",type=int,default=8501)
    p.add_argument("--no-browser",action="store_true")
    args=p.parse_args()
    if not all(1024<=x<=65535 for x in (args.api_port,args.ui_port)) or args.api_port==args.ui_port:
        p.error("Specify two distinct ports between 1024 and 65535")
    db=ROOT/".local"/(args.corpus+".sqlite3")
    if not db.is_file():
        p.error("Catalog missing; run setup_local.py first")
    if not all(port_free(x) for x in (args.api_port,args.ui_port)):
        p.error("A selected port is busy; choose different ports. No existing process was stopped.")
    api=f"http://127.0.0.1:{args.api_port}"
    ui=f"http://127.0.0.1:{args.ui_port}"
    env={**os.environ,"CAMPUSAI_DB":str(db),"CAMPUSAI_ENGINE":args.engine,"CAMPUSAI_API":api}
    if args.engine=="hybrid":
        env["CAMPUSAI_INDEX_DIR"] = str(ROOT / ".local" / "vectors" / args.corpus / str(args.api_port))
        try:
            with urllib.request.urlopen(env.get("CAMPUSAI_OLLAMA_URL","http://127.0.0.1:11434").rstrip("/")+"/api/tags",timeout=3) as response:
                tags = json.load(response)
                model = env.get("CAMPUSAI_LLM","qwen2.5:3b")
                names = {m.get("name") for m in tags.get("models", []) if isinstance(m,dict)}
                if model not in names and model + ":latest" not in names:
                    p.error(f"Missing local model {model}. Download it first with ollama pull {model}")
        except (OSError, ValueError, AttributeError):
            p.error("Ollama unavailable; start its local service first")
    children=[]
    try:
        children.append(subprocess.Popen([sys.executable,"-m","uvicorn","campusai.api:app","--host","127.0.0.1","--port",str(args.api_port)],cwd=ROOT,env=env))
        ready(api+"/health",children[-1])
        children.append(subprocess.Popen([sys.executable,"-m","streamlit","run","ui.py","--server.address","127.0.0.1","--server.port",str(args.ui_port),"--server.headless","true","--browser.gatherUsageStats","false"],cwd=ROOT,env=env))
        ready(ui+"/_stcore/health",children[-1])
        print(f"CampusAI: {ui} (Ctrl+C to stop)")
        if not args.no_browser:
            webbrowser.open(ui)
        while all(c.poll() is None for c in children):
            time.sleep(.5)
        raise RuntimeError("A CampusAI service exited; inspect terminal logs")
    except KeyboardInterrupt:
        print("Stopping CampusAI services")
    finally:
        for c in reversed(children):
            if c.poll() is None:
                c.terminate()
        for c in children:
            try:
                c.wait(timeout=8)
            except subprocess.TimeoutExpired:
                c.kill()
                c.wait()

if __name__=="__main__":
    main()
