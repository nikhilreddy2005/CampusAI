"""Re-fetch pinned candidates only, reject changed bytes, and inspect a text sample."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import hashlib
import json
import time
from urllib.parse import urlsplit
import httpx
from pypdf import PdfReader
from scripts.academic_inventory import inventory
from scripts.screen_discovered import MAX_BYTES, ROOT


def examine(client, url, digest):
    data = bytearray()
    with client.stream("GET", url) as response:
        response.raise_for_status()
        for block in response.iter_bytes():
            if len(data) + len(block) > MAX_BYTES:
                raise ValueError("Size limit")
            data.extend(block)
    if hashlib.sha256(data).hexdigest() != digest:
        return {"result": "changed"}
    pdf = PdfReader(BytesIO(data))
    count = len(pdf.pages)
    sample = any(len(page.extract_text().strip()) >= 40 for page in pdf.pages[:4])
    return {"result": "sampled" if sample else "needs-review", "pages": count}


def screen(group):
    with httpx.Client(timeout=15, follow_redirects=False, trust_env=False) as client:
        for row in group:
            time.sleep(1)
            try:
                report = examine(client, row["urls"][0], row["sha256"])
            except Exception as error:
                report = {"result": type(error).__name__}
            print("TEXT_SAMPLE", row["sha256"], json.dumps(report), flush=True)


if __name__ == "__main__":
    seeds = json.loads((ROOT / "data/sources/academic-pages.json").read_text())
    seeds += [entry["url"] for entry in json.loads(
        (ROOT / "data/sources/discovery-seeds.json").read_text())["seeds"]]
    hosts = {urlsplit(seed).hostname for seed in seeds}
    groups = defaultdict(list)
    for row in inventory():
        url = urlsplit(row["urls"][0])
        if row["check"] == "PDF header only" and url.hostname in hosts:
            groups[url.hostname].append(row)
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(screen, groups.values()))
