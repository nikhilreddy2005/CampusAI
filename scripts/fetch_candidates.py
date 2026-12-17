"""Download a fixed list of official-domain candidate PDFs for human review."""
import hashlib
import json
from pathlib import Path
import httpx

SOURCES = {
    "activity-rules.pdf":"https://app.ktu.edu.in/downloads/Rules_For_Assigning_Student_Activity_Points.pdf",
    "activity-tutorial.pdf":"https://app.ktu.edu.in/downloads/student_activitypoints_tutorial.pdf",
}
MAX_BYTES = 30*1024*1024

def main():
    root = Path("data/private/candidates")
    root.mkdir(parents=True,exist_ok=True)
    inventory = []
    with httpx.Client(timeout=60,follow_redirects=False) as client:
        for name,url in SOURCES.items():
            record = {"path":name,"source_url":url,"status":"unverified"}
            try:
                with client.stream("GET",url) as response:
                    response.raise_for_status()
                    data = bytearray()
                    for block in response.iter_bytes():
                        data.extend(block)
                        if len(data)>MAX_BYTES:
                            raise ValueError("File exceeds 30 MiB")
                if not data.startswith(b"%PDF-"):
                    raise ValueError("Response is not a PDF")
                path=root/name
                tmp=path.with_suffix(".tmp")
                tmp.write_bytes(data)
                tmp.replace(path)
                record["sha256"]=hashlib.sha256(data).hexdigest()
                record["bytes"]=len(data)
            except (httpx.HTTPError,ValueError) as e:
                record["error"]=str(e)
            inventory.append(record)
    (root/"inventory.json").write_text(json.dumps(inventory,indent=2),encoding="utf-8")
    print(json.dumps(inventory,indent=2))
    if any("error" in r for r in inventory):
        raise SystemExit(1)

if __name__=="__main__":
    main()
