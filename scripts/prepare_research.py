"""Reacquire exact audited mirrors into ignored local storage. Fail closed on drift."""
import importlib.util
import json
from pathlib import Path
import httpx
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("fetch_candidates",ROOT/"scripts/fetch_candidates.py")
fetch=importlib.util.module_from_spec(spec)
spec.loader.exec_module(fetch)

def main():
    entries={x["id"]:x for x in json.loads((ROOT/"data/sources/candidates.json").read_text(encoding="utf-8"))["sources"]}
    lock={x["id"]:x for x in json.loads((ROOT/"data/research/acquisition-lock.json").read_text(encoding="utf-8"))["records"]}
    root=ROOT/"data/private/research"
    root.mkdir(parents=True,exist_ok=True)
    docs=[]
    with httpx.Client(timeout=60,follow_redirects=False,trust_env=False) as client:
        for id in ("regulations-2019-gec","regulations-2024-cet"):
            entry=entries[id]
            rec=fetch.download(client,entry,root)
            if rec.get("sha256")!=lock[id]["sha256"]:
                raise RuntimeError(f"Download or checksum mismatch for {id}: {rec.get('error','source changed')}")
            docs.append({"id":id,"title":entry["title"],"version":"snapshot-2026-12-17","path":rec["path"],
                "source_url":entry["url"],"status":"research","scheme":entry["scheme_hint"],
                "effective_from":"2026-12-17","effective_to":"2026-12-18","sha256":rec["sha256"],
                "reviewed_by":"Audited institutional mirror; source-text research only; amendments not exhausted"})
    manifest=root/"manifest.json"
    manifest.write_text(json.dumps({"documents":docs},indent=2),encoding="utf-8")
    print(str(manifest))

if __name__=="__main__":
    main()
