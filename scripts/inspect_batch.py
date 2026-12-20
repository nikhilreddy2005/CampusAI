"""Fetch only the reviewed list. Print technical metadata without PDF content."""
import json
import time
from pathlib import Path

import httpx
from pypdf import PdfReader
from scripts.fetch_candidates import download
from scripts.screen_discovered import restricted

ROOT = Path(__file__).resolve().parents[1]


def main():
    entries = json.loads((ROOT / "data/sources/second-batch.json").read_text())["sources"]
    out = ROOT / "data/private/second-batch"
    out.mkdir(parents=True, exist_ok=True)
    records = []
    with httpx.Client(timeout=30, trust_env=False, follow_redirects=False) as client:
        for entry in entries:
            if restricted(entry):
                raise ValueError(entry["id"])
            time.sleep(0.6)
            item = download(client, entry, out)
            record = {"id": entry["id"], "status": "unverified"}
            if "sha256" in item:
                try:
                    pdf = PdfReader(out / item["path"])
                    record.update(sha256=item["sha256"], pages=len(pdf.pages),
                                  text_sample=any(bool(p.extract_text().strip()) for p in pdf.pages[:4]))
                except Exception as error:
                    record["error"] = type(error).__name__
            else:
                record["error"] = "unavailable"
            records.append(record)
            print("BATCH_RECORD", json.dumps(record), flush=True)
    (out / "inventory.json").write_text(json.dumps(records, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
