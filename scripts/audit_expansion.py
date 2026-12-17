"""Acquire curated academic PDF candidates; emit metadata, never source text."""
import importlib.util
import json
from pathlib import Path
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import time
import httpx

ROOT=Path(__file__).resolve().parents[1]
def load(name):
    spec=importlib.util.spec_from_file_location(name,ROOT/"scripts"/(name+".py"))
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
fetch=load("fetch_candidates")
audit=load("audit_regulations")
screen=load("screen_discovered")

def main():
    from urllib.parse import urlsplit
    entries=json.loads((ROOT/"data/sources/curated-expansion.json").read_text(encoding="utf-8"))["sources"]
    groups=defaultdict(list)
    for entry in entries:
        if screen.restricted(entry):
            raise ValueError("Out-of-scope personal/placement list")
        fetch.validate(entry)
        groups[urlsplit(entry["url"]).hostname].append(entry)
    root=ROOT/"data/private/curated"
    root.mkdir(parents=True,exist_ok=True)
    def per_host(entries):
        result=[]
        with httpx.Client(timeout=30,follow_redirects=False,trust_env=False) as client:
            for entry in entries:
                r=fetch.download(client,entry,root)
                if "error" not in r:
                    try:
                        r.update(audit.inspect(root/r["path"],{}))
                    except Exception as exc:
                        r["parse_error"]=f"{type(exc).__name__}: {exc}"
                r["status"]="unverified"
                result.append(r)
                time.sleep(.5)
        return result
    with ThreadPoolExecutor(max_workers=3) as pool:
        records=[r for group in pool.map(per_host,groups.values()) for r in group]
    result={"status":"technical acquisition only; scope and amendments not certified","requested":len(entries),
        "downloaded":sum("sha256" in r for r in records),
        "readable":sum(r.get("pages_with_text",0)>0 for r in records),
        "unique_readable_hashes":len({r["sha256"] for r in records if r.get("pages_with_text",0)>0}),
        "verified":0,"records":records}
    (root/"inventory.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps(result,indent=2))
    if not result["readable"]:
        raise SystemExit(1)
if __name__=="__main__":
    main()
