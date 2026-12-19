"""Run natural-language research cases through retrieval, selection and validation."""
import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from statistics import median
from time import perf_counter
from unittest.mock import patch

from campusai import config, generation
from campusai.clauses import MARKER, clause_excerpts, requested_clauses
from campusai.models import Ask
from campusai.retrieval import Retriever
from campusai.service import Service

ROOT = Path(__file__).resolve().parents[1]


def supports(case, claim):
    target = requested_clauses(case["annotation"]["clause"])
    def contains(span):
        body = " ".join(MARKER.sub("", span).casefold().split())
        return all(re.search(r"(?<!\w)" + re.escape(term.casefold()) + r"(?!\w)", body)
                   for term in case["answer_contains"])
    return any(contains(span) for span in clause_excerpts(claim.citation.quote, target))


def matches(case, answer):
    expected = case["expected_documents"]
    if not expected:
        return answer.status == "abstained" and not answer.claims
    return (answer.status == "answered"
            and all(c.citation.document_id in expected and c.text == c.citation.quote
                    for c in answer.claims)
            and any(supports(case, c) for c in answer.claims))


def run(model, suite="natural", strategy="hybrid-rerank"):
    cases = json.loads((ROOT / f"data/research/{suite}-benchmark.json").read_text(encoding="utf-8"))
    db = ROOT / ".local/research.sqlite3"
    if not db.is_file():
        raise FileNotFoundError(db)
    retriever = Retriever(db)
    retriever.strategy = strategy
    service = Service(retriever=retriever, engine="hybrid")
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    path = db.parent / f"research-{suite}-{model.replace(':','-')}-{stamp}.jsonl"
    print(model, "Report:", path, flush=True)
    original = generation.ollama
    times = []
    hits = negatives = 0
    try:
        with path.open("x", encoding="utf-8") as report:
            for case in cases:
                calls = []

                def trace(messages, **kwargs):
                    started = perf_counter()
                    raw = original(messages, **kwargs)
                    calls.append({"input": messages[-1]["content"], "output": raw,
                                  "seconds": perf_counter() - started})
                    return raw

                request = Ask.model_validate({**case["request"], "mode": "research"})
                with patch.object(generation, "ollama", trace):
                    answer = service.ask(request)
                ok = matches(case, answer)
                if case["expected_documents"]:
                    hits += ok
                    times.append(answer.latency_ms / 1000)
                else:
                    negatives += ok
                review = ok and any(not supports(case, c) for c in answer.claims)
                record = dict(strategy=strategy, model=model, case=case, passed=ok, review_extra=review, calls=calls,
                              response=answer.model_dump(mode="json"))
                print(json.dumps(record, ensure_ascii=False), file=report, flush=True)
                print(case["id"], "REVIEW" if review else "PASS" if ok else "MISS", answer.status,
                      f"{answer.latency_ms/1000:.2f}s (Ollama {sum(c['seconds'] for c in calls):.2f}s)", flush=True)
                if suite not in {"holdout", "blind"} and (not ok or review or suite == "challenge" or case["id"] == "natural-2024-lateral"):
                    for c in answer.claims:
                        print(f"Page {c.citation.page}: {c.text}")
                    if not answer.claims:
                        print(answer.reason)
                    print("Model responses:", [x["output"][:150] for x in calls])
    finally:
        if retriever.index is not None:
            retriever.index.close()
    positive = sum(bool(c["expected_documents"]) for c in cases)
    print(f"Same-quote hits {hits}/{positive} | Correct abstentions {negatives}/{len(cases)-positive}"
          f" | Total {hits+negatives}/{len(cases)} | Median positive latency excluding first {median(times[1:]):.2f}s")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--suite", choices=["natural", "challenge", "audit", "holdout", "blind"], default="natural")
    parser.add_argument("--model", default="qwen2.5:3b", choices=["qwen2.5:3b", "qwen2.5:1.5b"])
    parser.add_argument("--strategy", choices=["hybrid-rerank", "bm25"], default="hybrid-rerank")
    args = parser.parse_args()
    with patch.object(config, "LLM", args.model), patch.object(config, "MIN_DENSE", 0.45):
        run(args.model, args.suite, args.strategy)
