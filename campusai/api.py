import logging
from contextlib import asynccontextmanager
from threading import Lock
from fastapi import FastAPI, HTTPException
from .models import Ask, Answer
from .service import Service

log = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app):
    app.state.service = Service()
    app.state.lock = Lock()
    yield

app = FastAPI(title="CampusAI",version="0.2.0",lifespan=lifespan)

@app.get("/health")
def health():
    return {"status":"ok","engine":app.state.service.engine,"chunks":len(app.state.service.retriever.chunks),
            "note":"Model availability is checked on first retrieval/generation."}

@app.post("/ask",response_model=Answer)
def ask(request: Ask):
    try:
        with app.state.lock:
            return app.state.service.ask(request)
    except Exception:
        log.exception("RAG request failed")
        raise HTTPException(503,"Local pipeline unavailable. Check model downloads, Ollama and API logs.") from None
