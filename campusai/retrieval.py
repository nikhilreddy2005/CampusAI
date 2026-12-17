import hashlib
import json
import re
from contextlib import closing
from .catalog import applicable, connect, load_chunks
from . import config

def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())

def rrf(rankings, k=60):
    scores = {}
    for ranking in rankings:
        for rank, key in enumerate(dict.fromkeys(ranking), 1):
            scores[key] = scores.get(key, 0) + 1/(k+rank)
    return sorted(scores, key=lambda key: (-scores[key], key))

class Retriever:
    def __init__(self, db=config.DB, embed_model=config.EMBED_MODEL, rerank_model=config.RERANK_MODEL):
        self.db = db
        self.chunks = {c.id:c for c in load_chunks(db)}
        self.embed_model = embed_model
        self.rerank_model = rerank_model
        self.encoder = self.reranker = self.index = None

    def _ensure_index(self):
        if self.index is not None:
            return
        from sentence_transformers import SentenceTransformer
        from qdrant_client import QdrantClient, models
        self.encoder = SentenceTransformer(self.embed_model, device="cpu", trust_remote_code=False)
        chunks = list(self.chunks.values())
        digests = [hashlib.sha256(c.text.encode()).hexdigest() for c in chunks]
        cached = {}
        with closing(connect(self.db)) as conn, conn:
            for digest, vec in conn.execute("SELECT digest,vector FROM embeddings WHERE model=?", (self.embed_model,)):
                cached[digest] = json.loads(vec)
            missing = {d:c.text for d,c in zip(digests,chunks) if d not in cached}
            if missing:
                vectors = self.encoder.encode(list(missing.values()), normalize_embeddings=True, show_progress_bar=False).tolist()
                for digest, vector in zip(missing,vectors):
                    cached[digest] = vector
                conn.executemany("INSERT OR REPLACE INTO embeddings VALUES (?,?,?)", [(self.embed_model,d,json.dumps(cached[d])) for d in missing])
        index = QdrantClient(":memory:")
        index.create_collection("chunks", vectors_config=models.VectorParams(size=len(cached[digests[0]]), distance=models.Distance.COSINE))
        index.upsert("chunks", [models.PointStruct(id=c.id, vector=cached[d]) for c,d in zip(chunks,digests)])
        self.index = index

    def search(self, request, query=None, limit=5):
        import numpy as np
        from qdrant_client import models
        from rank_bm25 import BM25Okapi
        candidates = [c for c in self.chunks.values() if applicable(c.document, request)]
        if not candidates:
            return []
        query = query or request.question
        terms = tokenize(query)
        self._ensure_index()
        prefix = "Represent this sentence for searching relevant passages: " if "bge-small-en" in self.embed_model else ""
        vector = self.encoder.encode(prefix + query, normalize_embeddings=True).tolist()
        hits = self.index.query_points("chunks", query=vector,
            query_filter=models.Filter(must=[models.HasIdCondition(has_id=[c.id for c in candidates])]),
            limit=min(20,len(candidates)), score_threshold=config.MIN_DENSE).points
        dense = [str(hit.id) for hit in hits]
        tokenized = [tokenize(c.text) for c in candidates]
        lexical = []
        if terms and any(tokenized):
            scores = BM25Okapi(tokenized).get_scores(terms)
            stop = {"a","an","the","is","are","of","in","on","to","for","what","when","does","do","how","can","i","my","and"}
            meaningful = set(terms)-stop
            overlap = [len(meaningful & set(t)) for t in tokenized]
            positive = [i for i in np.argsort(-scores) if scores[i] > 0 and overlap[i] >= 1]
            if not positive:
                positive = sorted((i for i,v in enumerate(overlap) if v >= 2), key=lambda i:-overlap[i])
            lexical = [candidates[i].id for i in positive[:20]]
        fused = rrf([dense,lexical])[:12]
        if fused and self.rerank_model:
            from sentence_transformers import CrossEncoder
            if self.reranker is None:
                self.reranker = CrossEncoder(self.rerank_model, device="cpu", trust_remote_code=False)
            scores = self.reranker.predict([(query,self.chunks[cid].text) for cid in fused])
            fused = [cid for _,cid in sorted(zip(scores,fused), key=lambda x:-float(x[0]))]
        return [self.chunks[cid] for cid in fused[:limit]]
