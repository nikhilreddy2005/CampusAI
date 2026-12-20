import logging
from contextlib import asynccontextmanager
from threading import Lock
from fastapi import FastAPI, HTTPException
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from .models import Ask, Answer
from .service import Service

log = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app):
    app.state.service = Service()
    app.state.lock = Lock()
    try:
        yield
    finally:
        index = getattr(app.state.service.retriever, "index", None)
        if index is not None:
            index.close()

app = FastAPI(title="CampusAI",version="0.3.0",lifespan=lifespan)
app.add_middleware(TrustedHostMiddleware,allowed_hosts=["127.0.0.1","localhost","[::1]","testserver"])

@app.get("/health")
def health():
    return {"status":"ok","engine":app.state.service.engine,"chunks":len(app.state.service.retriever.chunks),
            "note":"Model availability is checked on first retrieval/generation."}

@app.get("/catalog")
def catalog():
    # Public metadata only. Never expose local paths, reviewers, raw chunks or private files.
    docs={}
    for c in app.state.service.retriever.chunks.values():
        d=c.document
        if d.status=="unverified":
            continue
        if d.key not in docs:
            docs[d.key]={"id":d.id,"version":d.version,"title":d.title,"status":d.status,
                "scheme":d.scheme,"semester":d.semester,"effective_from":str(d.effective_from),
                "effective_to":str(d.effective_to) if d.effective_to else None,"chunks":0}
        docs[d.key]["chunks"]+=1
    return {"documents":sorted(docs.values(),key=lambda d:(d["status"],d["id"],d["version"]))}

@app.post("/ask",response_model=Answer)
def ask(request: Ask):
    try:
        with app.state.lock:
            return app.state.service.ask(request)
    except Exception:
        log.exception("RAG request failed")
        raise HTTPException(503,"Local pipeline unavailable. Check model downloads, Ollama and API logs.") from None
