"""Read-only download/parse audit: collect metadata and clause presence, never promote trust."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import tempfile
import httpx
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("fetch_candidates",ROOT/"scripts/fetch_candidates.py")
fetch=importlib.util.module_from_spec(spec)
spec.loader.exec_module(fetch)

CHECKS={
    "order-2428-2025":{"order-number":r"2428\s*/\s*2025","waiver":r"permanent\s+waiver"},
    "order-1584-2023":{"order-number":r"1584\s*/\s*2023","conversion":r"10\s*\*\s*CGPA"},
    "order-2146-2024":{"order-number":r"2146\s*/\s*2024","mooc":r"MOOC"},
    "order-15-2022":{"honours":r"Honours"},
    "activity-rules":{"activity-points":r"activity\s+points","legacy-100":r"\b100\b","lateral-75":r"\b75\b"},
    "regulations-2019-gec":{"cohort":r"2019","attendance-clause":r"R\s*6\s*\.\s*6","structure-clause":r"R\s*3\s*\.\s*1"},
    "regulations-2024-cet":{"cohort":r"2024","activity-clause":r"R\s*10\s*\.\s*1","graduation-clause":r"R\s*11\s*\.\s*1"},
    "regulations-2024-sist":{"cohort":r"2024","activity-clause":r"R\s*10\s*\.\s*1","graduation-clause":r"R\s*11\s*\.\s*1"},
}

def inspect(path,patterns):
    reader=PdfReader(path)
    if reader.is_encrypted:
        raise ValueError("Encrypted PDF")
    if len(reader.pages)>500:
        raise ValueError("PDF exceeds 500 pages")
    pages=[page.extract_text() or "" for page in reader.pages]
    return {"pages":len(pages),"pages_with_text":sum(bool(p.strip()) for p in pages),
        "sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
        "clause_page_candidates":{name:[i for i,p in enumerate(pages,1) if re.search(pattern,p,re.I)] for name,pattern in patterns.items()}}

def main():
    entries=json.loads((ROOT/"data/sources/candidates.json").read_text(encoding="utf-8"))["sources"]
    records=[]
    with tempfile.TemporaryDirectory() as tmp, httpx.Client(timeout=40,follow_redirects=False,trust_env=False) as client:
        for entry in entries:
            if entry["id"] not in CHECKS:
                continue
            rec=fetch.download(client,entry,Path(tmp))
            if "error" not in rec:
                try:
                    rec.update(inspect(Path(tmp)/rec["path"],CHECKS[entry["id"]]))
                except Exception as exc:
                    rec["parse_error"]=f"{type(exc).__name__}: {exc}"
            rec["status"]="unverified"
            records.append(rec)
    print(json.dumps({"purpose":"technical acquisition audit only; not applicability verification","records":records},indent=2))
    # A partial acquisition is recorded honestly; lack of any readable PDFs is a failed audit.
    if not any(r.get("pages_with_text",0)>0 for r in records):
        raise SystemExit(1)

if __name__=="__main__":
    main()
