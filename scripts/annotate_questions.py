"""Prepare evidence candidates for all draft questions. No invented answers or trust promotion."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from campusai.baseline import LexicalRetriever, terms
from campusai.models import Ask

def annotate(rows,retriever):
    output=[]
    for row in rows:
        # Reframe current-policy drafts as research into fixed PDF snapshots.
        question=row["question"]
        q=question.replace("What do the applicable B.Tech","What do the B.Tech").replace("scheme documents specify","regulation copy specify")
        request=Ask(question=q,scheme=row["scheme"],as_of="2026-12-17",mode="research")
        chunks=retriever.search(request,limit=3)
        evidence=[]
        for c in chunks:
            evidence.append({"document_id":c.document.id,"version":c.document.version,
                "source_url":c.document.source_url,"page":c.page,"chunk_id":c.id,
                "text_sha256":hashlib.sha256(c.text.encode()).hexdigest(),
                "shared_terms":sorted(set(terms(q)) & set(terms(c.text)))})
        output.append({**row,"research_question":q,"observation_date":"2026-12-17",
            "candidate_evidence":evidence,"gold_answer":None,"expected_evidence":None,
            "status":"candidate-evidence-only" if evidence else "no-candidate-evidence"})
    return output

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,default=ROOT/"data/private/review-queue.json")
    args=p.parse_args()
    rows=json.loads((ROOT/"data/sources/question-bank-200.json").read_text(encoding="utf-8"))["questions"]
    result=annotate(rows,LexicalRetriever())
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps({"status":"unreviewed retrieval suggestions, not gold labels","questions":result},indent=2),encoding="utf-8")
    print(json.dumps({"questions":len(result),"with_candidates":sum(bool(x["candidate_evidence"]) for x in result),
        "gold_annotations":0,"output":str(args.output)},indent=2))

if __name__=="__main__":
    main()
