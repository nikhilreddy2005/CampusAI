"""Time the first and repeated research search without invoking Ollama."""
import json
import os
from pathlib import Path
from time import perf_counter
from unittest.mock import patch


def main():
    start = perf_counter()
    from campusai.models import Ask
    from campusai.retrieval import Retriever
    from campusai import config
    root = Path(__file__).resolve().parents[1]
    db = root / ".local/research.sqlite3"
    if not db.is_file():
        raise FileNotFoundError(db)
    case = json.loads((root / "data/research/natural-benchmark.json").read_text(encoding="utf8"))[0]
    request = Ask(**case["request"], mode="research")
    retriever = Retriever(db)
    retriever.strategy = "hybrid-rerank"
    print("HF_HUB_OFFLINE:", os.getenv("HF_HUB_OFFLINE", "unset"))
    print(f"Catalog and app imports: {perf_counter()-start:.2f}s", flush=True)
    start = perf_counter()
    import qdrant_client
    import sentence_transformers as st
    imports = perf_counter() - start
    print(f"Search library imports: {imports:.2f}s", flush=True)

    def timed(label, fn):
        def call(*args, **kwargs):
            then = perf_counter()
            result = fn(*args, **kwargs)
            print(f"{label}: {perf_counter()-then:.2f}s", flush=True)
            return result
        return call

    try:
        with patch.object(config, "MIN_DENSE", 0.45), \
             patch.object(st, "SentenceTransformer", timed("Encoder load", st.SentenceTransformer)), \
             patch.object(st, "CrossEncoder", timed("Reranker load", st.CrossEncoder)):
            start = perf_counter()
            retriever._ensure_index()
            print(f"Index setup including encoder load: {perf_counter()-start:.2f}s")
            first = retriever.search(request)
            print(f"First retrieval including search imports: {imports+perf_counter()-start:.2f}s")
            print("Pages:", [c.page for c in first])
            repeat = timed("Repeat retrieval", retriever.search)(request)
            print("Same ranked chunks:", [c.id for c in first] == [c.id for c in repeat])
    finally:
        if retriever.index is not None:
            retriever.index.close()


if __name__ == "__main__":
    main()
