"""Validate manually supplied independent review records against the indexed snapshot.

This validates metadata and quote provenance, not the identity or competence
of the reviewer. It never writes review records or claims university approval.
"""
import argparse
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from campusai.catalog import applicable, load_chunks
from campusai.config import DB
from campusai.models import Ask
from campusai.generation import normalize

def validate(drafts,reviews,chunks):
    by_id={d["id"]:d for d in drafts}
    by_chunk={c.id:c for c in chunks}
    seen=set()
    accepted=[]
    for r in reviews:
        key=r["id"]
        if key not in by_id or key in seen:
            raise ValueError(f"Unknown or repeated review: {key}")
        seen.add(key)
        d=by_id[key]
        if not isinstance(r.get("reviewer"), str) or not r["reviewer"].strip() or r.get("independent_review_attested") is not True:
            raise ValueError(f"Independent reviewer attestation required: {key}")
        if r.get("decision") not in {"answerable","unanswerable"}:
            raise ValueError(f"Invalid decision: {key}")
        request=Ask(question=d["question"],scheme=d["scheme"],mode="research",as_of="2026-12-17")
        evidence=r.get("evidence",[])
        if r["decision"]=="answerable":
            if not evidence or not isinstance(r.get("gold_answer"), str) or not r["gold_answer"].strip():
                raise ValueError(f"Missing answer or evidence: {key}")
            for e in evidence:
                c=by_chunk.get(e["chunk_id"])
                if c is None or not applicable(c.document,request) or e["document_id"]!=c.document.id or e["version"]!=c.document.version or e["page"]!=c.page:
                    raise ValueError(f"Evidence metadata mismatch: {key}")
                quote=normalize(e["quote"])
                if len(quote)<12 or quote not in normalize(c.text):
                    raise ValueError(f"Evidence quote mismatch: {key}")
        elif evidence or r.get("gold_answer") or not isinstance(r.get("reason"), str) or not r["reason"].strip():
            raise ValueError(f"Unanswerable review requires reason and no answer/evidence: {key}")
        accepted.append(key)
    return {"drafts":len(drafts),"structurally_valid_attested_reviews":len(accepted),
        "remaining":len(drafts)-len(accepted),"current_policy_verified":False,
        "note":"Review attestations and answer entailment are not independently authenticated by software."}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("reviews",type=Path)
    args=p.parse_args()
    drafts=json.loads((ROOT/"data/sources/question-bank-200.json").read_text(encoding="utf-8"))["questions"]
    reviews=json.loads(args.reviews.read_text(encoding="utf-8"))["reviews"]
    print(json.dumps(validate(drafts,reviews,load_chunks(DB)),indent=2))
if __name__=="__main__":
    main()
