"""Bounded acquisition screening of discovered URLs, not academic verification."""
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
import time
import re
from urllib.parse import unquote
import httpx

ROOT=Path(__file__).resolve().parents[1]
MAX_BYTES=12*1024*1024

def restricted(record):
    # Exclude personal and placement lists even when they are publicly linked.
    label=unquote(record["title"]+" "+record["url"]).lower()
    return bool(re.search(r"faculty[ _-]*list|student[s]?[ _-]*list|passout|placement|roll[ _-]*list|admission[ _-]*list|rank[ _-]*list|mark[ _-]*list|personal[ _-]*record",label))

def inspect(client,record,download=False):
    url=record["url"]
    out={"id":record["id"],"url":url,"status":"unverified"}
    try:
        with client.stream("GET" if download else "HEAD",url) as r:
            out.update(http_status=r.status_code,content_type=r.headers.get("content-type"),content_length=r.headers.get("content-length"))
            r.raise_for_status()
            if download:
                data=bytearray()
                for part in r.iter_bytes():
                    if len(data)+len(part)>MAX_BYTES:
                        raise ValueError("PDF exceeds screening cap")
                    data.extend(part)
                if not data.startswith(b"%PDF-"):
                    raise ValueError("Not a PDF")
                out.update(sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),technical_status="pdf-header-checked")
            else:
                out["technical_status"]="head-success"
    except (httpx.HTTPError,ValueError) as exc:
        out.update(technical_status="unavailable",error=str(exc))
    return out

def academic_candidate(row):
    label = unquote(row["title"] + " " + row["url"]).lower()
    return (not restricted(row)
            and not re.search(r"m[. _-]*tech|mba|mca|ph[. -]*d|accredit|provisionalorder|timetable|nominal|roster|allotment|result|student.?detail|attendance.?sheet|faculty.?profile|[.]xlsx", label)
            and bool(re.search(r"syllab|curricul|b[. _-]*tech|calend[ae]r|academic|regulation|ordinance|internship|honours|credit|mooc|semester|scheme|ktu.*order", label)))


def main(full=False):
    source=json.loads((ROOT/"data/sources/discovered-2026-12-17.json").read_text(encoding="utf-8"))["sources"]
    seeds=json.loads((ROOT/"data/sources/discovery-seeds.json").read_text(encoding="utf-8"))["seeds"]
    allowed={urlsplit(s["url"]).hostname for s in seeds}
    groups=defaultdict(list)
    excluded=0
    for x in source:
        if restricted(x) or (full and not academic_candidate(x)):
            excluded+=1
            continue
        u=urlsplit(x["url"])
        if u.scheme=="https" and u.hostname in allowed and not u.username and not u.password and u.port in (None,443):
            groups[u.hostname].append(x)
    def per_host(rows):
        out=[]
        with httpx.Client(timeout=10,follow_redirects=False,trust_env=False) as client:
            for i,row in enumerate(rows):
                out.append(inspect(client,row,download=full or i<2))
                time.sleep(1 if full else .35)
        return out
    with ThreadPoolExecutor(max_workers=4) as pool:
        results=[r for group in pool.map(per_host,groups.values()) for r in group]
    root=ROOT/"data/private"
    root.mkdir(parents=True,exist_ok=True)
    (root/("academic-screening.json" if full else "source-screening.json")).write_text(json.dumps(results,indent=2),encoding="utf-8")
    if full:
        for item in results:
            print("ACADEMIC_SAMPLE", item["id"], item.get("sha256", "unavailable"), item.get("bytes", 0))
    print(json.dumps({"screened":len(results),"excluded_by_scope":excluded,"head_success":sum(r.get("technical_status")=="head-success" for r in results),
        "pdf_header_checked":sum(r.get("technical_status")=="pdf-header-checked" for r in results),
        "distinct_sample_hashes":len({r["sha256"] for r in results if "sha256" in r}),
        "unavailable":sum(r.get("technical_status")=="unavailable" for r in results),
        "verified_for_current_policy":0},indent=2))

if __name__=="__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--academic", action="store_true")
    main(parser.parse_args().academic)
