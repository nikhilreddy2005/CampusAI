"""Compare evidence selection on saved candidates, without retrieval or retries."""
import json
from pathlib import Path
from unittest.mock import patch

from campusai import config, generation
from campusai.catalog import applicable, load_chunks
from campusai.clauses import requested_clauses
from campusai.models import Ask
from campusai.service import grounded_claims


def main():
    root = Path(__file__).resolve().parents[1]
    rows = json.loads((root / ".local/academic_rag_results.json").read_text(encoding="utf-8"))
    cases = json.loads((root / "data/research/natural-benchmark.json").read_text(encoding="utf-8"))
    saved = {row["id"]: row for row in rows}
    chunks = {c.id: c for c in load_chunks(root / ".local/research.sqlite3")}
    samples = []
    for case in cases:
        if not case["expected_documents"]:
            continue
        row = saved[case["id"]]
        req = Ask.model_validate({**case["request"], "mode": "research"})
        if row["question"] != req.question:
            raise ValueError("Benchmark changed since the saved run")
        candidates = [chunks[i] for i in row["response"]["retrieved"][:5]]
        samples.append((case, req, [c for c in candidates if applicable(c.document, req)]))

    original = generation.ollama
    for model in ("qwen2.5:1.5b", "qwen2.5:3b"):
        print(model, flush=True)
        hits = 0
        with patch.object(config, "LLM", model):
            for case, req, candidates in samples:
                responses = []

                def trace(messages, **kwargs):
                    raw = original(messages, **kwargs)
                    responses.append(raw)
                    return raw

                with patch.object(generation, "ollama", trace):
                    selected = generation.LocalGenerator().answer(req, candidates)
                claims = grounded_claims(req, candidates, selected)
                target = requested_clauses(case["annotation"]["clause"])
                hit = any(c.citation.document_id in case["expected_documents"]
                          and target & requested_clauses(c.text)
                          and all(t.casefold() in c.text.casefold() for t in case["answer_contains"])
                          for c in claims)
                hits += int(hit)
                if not responses:
                    state = "no options"
                elif selected:
                    state = "selected " + str(len(selected)) if claims else "validation rejected"
                else:
                    try:
                        state = ("explicit abstention" if json.loads(responses[0]).get("evidence_ids") == []
                                 else "invalid selection")
                    except (ValueError, AttributeError):
                        state = "malformed JSON"
                print(case["id"], "HIT" if hit else "MISS", state, flush=True)
        print(f"Same-quote matches: {hits}/{len(samples)}")


if __name__ == "__main__":
    main()
