from time import perf_counter
from .models import Answer
from .retrieval import Retriever
from .generation import LocalGenerator
from .catalog import applicable

class Service:
    def __init__(self,retriever=None,generator=None):
        self.retriever = retriever if retriever is not None else Retriever()
        self.generator = generator if generator is not None else LocalGenerator()

    def ask(self,request):
        start = perf_counter()
        seen = []
        query = request.question
        for attempt in (1,2):
            chunks = self.retriever.search(request,query=query)
            seen.extend(c.id for c in chunks if c.id not in seen)
            if chunks:
                claims = self.generator.answer(request,chunks)
                if claims:
                    return Answer(status="answered",claims=claims,mode=request.mode,
                        retrieved=seen,attempts=attempt,latency_ms=round((perf_counter()-start)*1000))
            if attempt == 1:
                if not any(applicable(c.document,request) for c in self.retriever.chunks.values()):
                    break
                query = self.generator.rewrite(request.question)
                if query.strip().casefold() == request.question.strip().casefold():
                    break
        return Answer(status="abstained",reason="No sufficiently supported answer found in applicable sources.",
            mode=request.mode,retrieved=seen,attempts=attempt,latency_ms=round((perf_counter()-start)*1000))
