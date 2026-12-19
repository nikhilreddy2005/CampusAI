"""Build a separate, searchable PDF review corpus. No application catalog writes."""
import argparse
import hashlib
import json
from pathlib import Path
import sqlite3
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DB = ROOT / ".local/review-pages.sqlite3"


def sources(include_batch=False):
    extra = json.loads((DATA / "research/review-sources.json").read_text())["sources"]
    locked = json.loads((DATA / "research/acquisition-lock.json").read_text())["records"]
    for item in locked:
        if item["id"] in {"regulations-2019-gec", "regulations-2024-cet"}:
            yield "research", item
    for item in extra:
        yield "curated", item
    if include_batch:
        records = json.loads((DATA / "research/second-batch-lock.json").read_text())["records"]
        seen = {r["sha256"] for r in extra + locked}
        for item in records:
            if item.get("text_sample") and item["sha256"] not in seen:
                seen.add(item["sha256"])
                yield "second-batch", item


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--include-batch", action="store_true")
    args = parser.parse_args()
    DB.parent.mkdir(exist_ok=True)
    with sqlite3.connect(DB) as con:
        con.execute("BEGIN")
        con.execute("DROP TABLE IF EXISTS pages")
        con.execute("CREATE VIRTUAL TABLE pages USING fts5(doc UNINDEXED, digest UNINDEXED, page UNINDEXED, body)")
        seen = set()
        for folder, item in sources(args.include_batch):
            base = (DATA / "private" / folder).resolve()
            path = (base / (item["id"] + ".pdf")).resolve()
            if path.parent != base or path.suffix != ".pdf":
                raise ValueError(path)
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if digest != item["sha256"] or digest in seen:
                raise ValueError(f"Changed or duplicate file {path}")
            seen.add(digest)
            pdf = PdfReader(path)
            if len(pdf.pages) != item["pages"]:
                raise ValueError(path)
            for page, obj in enumerate(pdf.pages, 1):
                body = " ".join(obj.extract_text().split())
                if body:
                    con.execute("INSERT INTO pages VALUES(?,?,?,?)", (item["id"], digest, page, body))
        print(con.execute("SELECT count(distinct doc), count(*) FROM pages").fetchone())


if __name__ == "__main__":
    main()
