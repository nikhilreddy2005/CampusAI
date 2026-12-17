"""Fetch repository-curated PDF candidates; never mark downloads verified."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlparse
import httpx

ROOT=Path(__file__).resolve().parents[1]
MAX_BYTES=30*1024*1024
ALLOWED={"app.ktu.edu.in","gecskp.ac.in","me.cet.ac.in","www.meaec.edu.in","www.marian.ac.in","ece.cet.ac.in","sist.ac.in","www.iiet.org.in","www.nssce.ac.in","ee.cet.ac.in","www.sctce.ac.in","www.mangalam.ac.in","gecskp.ac.in","www.marian.ac.in","cse.cet.ac.in","www.ee.cet.ac.in","www.meaec.edu.in","www.nssce.ac.in"}

def validate(entry):
    parsed=urlparse(entry["url"])
    if parsed.scheme!="https" or parsed.hostname not in ALLOWED or parsed.username or parsed.password or parsed.port not in (None,443):
        raise ValueError("URL must use HTTPS and an allowlisted source host")
    if not re.fullmatch(r"[a-z0-9-]+",entry["id"]):
        raise ValueError("Invalid candidate ID")
    if entry["kind"]!="pdf" or entry["status"]!="unverified":
        raise ValueError("Only unverified PDF candidates may be fetched")

def download(client,entry,root):
    validate(entry)
    record={**entry,"path":entry["id"]+".pdf"}
    try:
        with client.stream("GET",entry["url"]) as response:
            response.raise_for_status()
            data=bytearray()
            for block in response.iter_bytes():
                if len(data)+len(block)>MAX_BYTES:
                    raise ValueError("File exceeds 30 MiB")
                data.extend(block)
        if not data.startswith(b"%PDF-"):
            raise ValueError("Response is not a PDF")
        path=root/record["path"]
        tmp=path.with_suffix(".tmp")
        tmp.write_bytes(data)
        tmp.replace(path)
        record.update(sha256=hashlib.sha256(data).hexdigest(),bytes=len(data))
    except (httpx.HTTPError,ValueError,OSError) as e:
        record["error"]=str(e)
    return record

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--include-mirrors",action="store_true",help="Also fetch listed institutional reference copies; none become verified")
    args=parser.parse_args()
    entries=json.loads((ROOT/"data/sources/candidates.json").read_text(encoding="utf-8"))["sources"]
    root=ROOT/"data/private/candidates"
    root.mkdir(parents=True,exist_ok=True)
    selected=[e for e in entries if e["kind"]=="pdf" and (e["origin"]=="official" or args.include_mirrors)]
    with httpx.Client(timeout=60,follow_redirects=False,trust_env=False) as client:
        inventory=[download(client,e,root) for e in selected]
    (root/"inventory.json").write_text(json.dumps(inventory,indent=2),encoding="utf-8")
    print(json.dumps(inventory,indent=2))
    if any("error" in r for r in inventory):
        raise SystemExit(1)

if __name__=="__main__":
    main()
