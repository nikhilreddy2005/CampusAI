import json
from statistics import mean
import math
from time import perf_counter
from .models import Ask
from .service import Service

def evaluate(path,mode,generate=False):
    rows = json.loads(path.read_text(encoding="utf-8"))
    if not rows:
        raise ValueError("Empty benchmark")
    service = Service()
    details = []
    for row in rows:
        req = Ask.model_validate({**row["request"],"mode":mode})
        expected = set(row["expected_documents"])
        start = perf_counter()
        chunks = service.retriever.search(req)
        ids = [c.document.id for c in chunks]
        hits = expected & set(ids)
        rank = next((i for i,cid in enumerate(ids,1) if cid in expected),None)
        result = {"id":row["id"],"expected_documents":sorted(expected),"retrieved_documents":ids,
            "recall_at_5":len(hits)/len(expected) if expected else None,
            "reciprocal_rank":1/rank if rank else (0 if expected else None),
            "latency_ms":round((perf_counter()-start)*1000,3),
            "negative_retrieval_empty":not ids if not expected else None}
        if generate:
            answer = service.ask(req)
            actual = " ".join(c.text for c in answer.claims).casefold()
            terms = row.get("answer_contains",[])
            result.update(status=answer.status,
                abstention_correct=(answer.status=="abstained") == (not expected),
                answer_contains_correct=all(t.casefold() in actual for t in terms) if terms else None,
                citation_document_precision=(sum(c.citation.document_id in expected for c in answer.claims)/len(answer.claims)) if answer.claims else None,
                answer_latency_ms=answer.latency_ms)
        details.append(result)
    keys = ["recall_at_5","reciprocal_rank","latency_ms","abstention_correct","answer_contains_correct","citation_document_precision","answer_latency_ms","negative_retrieval_empty"]
    summary = {k:mean(vals) for k in keys if (vals := [r[k] for r in details if r.get(k) is not None])}
    for key in ("latency_ms","answer_latency_ms"):
        values=sorted(r[key] for r in details if r.get(key) is not None)
        if values:
            for pct in (50,95):
                summary[f"{key}_p{pct}"]=values[max(0,math.ceil(len(values)*pct/100)-1)]
    return {"count":len(rows),"mode":mode,"engine":service.engine,
        "retrieval_strategy":getattr(service.retriever,"strategy","bm25"),
        "generation_enabled":generate,"summary":summary,"cases":details}
