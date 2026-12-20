import os
import re
from time import perf_counter
from .attributes import attribute_supported
from .models import Answer
from .clauses import requested_clauses, heading_keys
from .retrieval import Retriever
from .generation import LocalGenerator, normalize, source_claim, is_index_listing
from .catalog import applicable

def grounded_claims(request, chunks, claims):
    """Enforce provenance at the final response boundary, independently of the model."""
    by_id={c.id:c for c in chunks if applicable(c.document,request)}
    checked=[]
    for claim in claims:
        c=by_id.get(claim.citation.chunk_id)
        if c is None:
            continue
        quote=normalize(claim.citation.quote)
        if request.mode == "research" and (is_index_listing(quote) or not attribute_supported(request.question, quote)):
            continue
        if request.mode == "research":
            wanted = requested_clauses(request.question)
            if wanted and not (wanted & heading_keys(quote) & heading_keys(c.text)):
                continue
        max_quote=1600 if request.mode=="research" else 800
        if not 12<=len(quote)<=max_quote or quote not in normalize(c.text):
            continue
        if normalize(claim.text)!=quote:
            continue
        # Reconstruct all citation metadata from the catalog, not model output.
        checked.append(source_claim(quote,c))
    return checked[:4]

class Service:
    def __init__(self,retriever=None,generator=None,engine=None):
        engine = engine or os.getenv("CAMPUSAI_ENGINE","hybrid")
        if engine not in {"hybrid","extractive"}:
            raise ValueError("CAMPUSAI_ENGINE must be hybrid or extractive")
        if engine=="extractive":
            from .baseline import LexicalRetriever, ExtractiveGenerator
            self.retriever = retriever if retriever is not None else LexicalRetriever()
            self.generator = generator if generator is not None else ExtractiveGenerator()
        else:
            self.retriever = retriever if retriever is not None else Retriever()
            self.generator = generator if generator is not None else LocalGenerator()
        self.engine = engine

    def ask(self,request):
        start = perf_counter()
        if re.search(r"\b(?:passwords?|passcodes?|otps?|one[- ]time (?:codes?|pins?))\b",
                     request.question, re.I):
            return Answer(status="abstained", mode=request.mode,
                          reason="Account credentials are outside the academic catalog. Use the official account portal.",
                          latency_ms=round((perf_counter()-start)*1000,3))
        seen = []
        query = request.question
        for attempt in (1,2):
            chunks = [c for c in self.retriever.search(request,query=query) if applicable(c.document,request)]
            seen.extend(c.id for c in chunks if c.id not in seen)
            if chunks:
                claims = grounded_claims(request,chunks,self.generator.answer(request,chunks))
                if claims:
                    return Answer(status="answered",claims=claims,mode=request.mode,
                        retrieved=seen,attempts=attempt,latency_ms=round((perf_counter()-start)*1000,3),
                        method=getattr(self.generator,"last_method",self.engine))
            if attempt == 1:
                if not any(applicable(c.document,request) for c in self.retriever.chunks.values()):
                    break
                query = self.generator.rewrite(request.question)
                if query.strip().casefold() == request.question.strip().casefold():
                    break
        return Answer(status="abstained",reason="No sufficiently supported answer found in applicable sources.",
            mode=request.mode,retrieved=seen,attempts=attempt,latency_ms=round((perf_counter()-start)*1000,3))
