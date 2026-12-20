"""Build a deduplicated manifest of candidate PDFs. This never changes the app catalog."""
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from scripts.review_corpus import DATA, sources
from scripts.screen_discovered import restricted


def inventory():
    lookup = {}
    for file in ("candidates", "discovered-2026-12-17", "second-batch", "curated-expansion"):
        for item in json.loads((DATA / f"sources/{file}.json").read_text(encoding="utf8"))["sources"]:
            lookup[item["id"]] = item
    rows = {}
    def add(item, check):
        meta = lookup.get(item["id"], {})
        url = item.get("url") or meta["url"]
        title = item.get("title") or meta.get("title") or item["id"]
        digest = item["sha256"]
        parsed = urlsplit(url)
        if (parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password
                or parsed.port not in (None, 443) or not re.fullmatch("[a-f0-9]{64}", digest)
                or restricted(dict(url=url, title=title))):
            raise ValueError(item["id"])
        row = rows.setdefault(digest, dict(sha256=digest, status="unverified", check=check,
                                           title=title, urls=[]))
        if url not in row["urls"]:
            row["urls"].append(url)

    for folder, item in sources(True):
        add(item, "sampled text" if folder == "second-batch" else "review corpus")
    for name in ("academic-screening", "additional-screening"):
        for item in json.loads((DATA / f"research/{name}.json").read_text(encoding="utf8"))["records"]:
            add(item, "PDF header only")
    return list(rows.values())


if __name__ == "__main__":
    from collections import Counter
    records = inventory()
    output = DATA / "private/academic-inventory.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(records, indent=2), encoding="utf8")
    print(len(records), Counter(r["check"] for r in records))
