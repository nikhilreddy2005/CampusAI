"""Run from the project root with python -m scripts.compare_demo_models."""
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

from campusai import config
from campusai.catalog import ingest
from campusai.generation import LocalGenerator
from campusai.models import Ask
from campusai.retrieval import Retriever
from campusai.service import Service


CASES = [
    ("When does the simulated course registration window close?", "15 January 2027"),
    ("Whose approval is needed for course registration?", "adviser approval"),
    ("When must the laboratory report be submitted?", "seven days"),
    ("Who reviews late course registration requests?", "academic office"),
    ("What information is recorded in the laboratory log?", "observations and results"),
    ("How much is the course registration fee?", None),
    ("How many marks are awarded for the laboratory report?", None),
    ("What is the annual hostel accommodation fee?", None),
    ("What is the university scholarship amount?", None),
    ("What font size must be used in the laboratory report?", None),
]


def benchmark(retriever, model):
    config.LLM = model
    service = Service(retriever, LocalGenerator(), engine="hybrid")
    print(f"\n{model}", flush=True)
    requests = [Ask(question=q, scheme="2024", semester=3, as_of="2026-12-17", mode="demo")
                for q, _ in CASES]
    warmup = service.ask(requests[0])
    print(f"Warm-up (excluded): {warmup.latency_ms/1000:.2f}s")
    times = []
    supported = rejected = fallbacks = 0
    for request, (_, expected) in zip(requests, CASES):
        answer = service.ask(request)
        times.append(answer.latency_ms / 1000)
        fallbacks += answer.method == "extractive-fallback"
        if expected is None:
            ok = answer.status == "abstained" and not answer.claims
            rejected += ok
        else:
            ok = (answer.status == "answered" and bool(answer.claims)
                  and all(expected.lower() in c.text.lower() and c.text == c.citation.quote
                          for c in answer.claims))
            supported += ok
        print(f"{'PASS' if ok else 'FAIL'} {times[-1]:.2f}s {answer.method or answer.status} "
              f"{request.question}", flush=True)
        for claim in answer.claims:
            print("  ", claim.text)
    print(f"Supported {supported}/5 | Correct abstentions {rejected}/5 | "
          f"Total {supported+rejected}/10 | Fallbacks {fallbacks} | Warm median {median(times):.2f}s")


def main():
    original = config.MIN_DENSE, config.LLM
    with TemporaryDirectory() as folder:
        db = Path(folder) / "demo.sqlite3"
        ingest(Path(__file__).resolve().parents[1] / "data/demo/manifest.json", db)
        retriever = Retriever(db)
        retriever.strategy = "hybrid-rerank"
        try:
            config.MIN_DENSE = 0.67
            for model in ("qwen2.5:1.5b", "qwen2.5:3b"):
                benchmark(retriever, model)
        finally:
            config.MIN_DENSE, config.LLM = original
            if retriever.index is not None:
                retriever.index.close()


if __name__ == "__main__":
    main()
