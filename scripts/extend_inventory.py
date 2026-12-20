"""Screen additional institutional pages once per host, keeping PDF bodies private."""
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit
import json
import time

import httpx

from scripts.discover_sources import MAX_HTML, extract
from scripts.screen_discovered import ROOT, academic_candidate, inspect


def main():
    directory = ROOT / "data/sources"
    seeds = json.loads((directory / "academic-pages.json").read_text())
    known = {r["id"] for r in json.loads(
        (directory / "discovered-2026-12-17.json").read_text(encoding="utf8"))["sources"]}
    previous = json.loads((ROOT / "data/research/additional-screening.json").read_text(encoding="utf8"))["records"]
    known.update(r["id"] for r in previous)
    hosts = {urlsplit(url).hostname for url in seeds}
    groups = {host: {} for host in hosts}
    with httpx.Client(timeout=12, follow_redirects=False, trust_env=False) as client:
        for seed in seeds:
            try:
                with client.stream("GET", seed) as response:
                    response.raise_for_status()
                    data = bytearray()
                    for block in response.iter_bytes():
                        data.extend(block)
                        if len(data) > MAX_HTML:
                            raise ValueError("HTML size limit")
                for row in extract(seed, data.decode("utf8", "replace"), hosts):
                    if row["id"] not in known and academic_candidate(row) and not urlsplit(row["url"]).query:
                        groups[urlsplit(row["url"]).hostname][row["id"]] = row
            except (httpx.HTTPError, ValueError):
                print("Page unavailable", seed)
            time.sleep(0.6)

    def screen(rows):
        with httpx.Client(timeout=12, follow_redirects=False, trust_env=False) as client:
            for row in list(rows.values())[:50]:
                time.sleep(1)
                item = inspect(client, row, download=True)
                if "sha256" in item:
                    print("PDF_CANDIDATE", json.dumps(dict(row, sha256=item["sha256"], bytes=item["bytes"])), flush=True)

    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(screen, groups.values()))


if __name__ == "__main__":
    main()
