import hashlib
import json
import re
import os
from pathlib import Path
from contextlib import closing
from .catalog import applicable, connect, load_chunks
from . import config

def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())

def retrieval_text(text):
    """Compact long PDF dot leaders for models only. Keep original chunks for citations."""
    return re.sub(r"\.{8,}", " ", text)

def rrf(rankings, k=60):
    scores = {}
    for ranking in rankings:
        for rank, key in enumerate(dict.fromkeys(ranking), 1):
            scores[key] = scores.get(key, 0) + 1/(k+rank)
    return sorted(scores, key=lambda key: (-scores[key], key))

STRATEGIES = {"dense", "bm25", "hybrid", "hybrid-rerank"}

def select_rankings(dense, lexical, strategy):
    if strategy == "dense":
        return list(dense)
    if strategy == "bm25":
        return list(lexical)
    if strategy in {"hybrid", "hybrid-rerank"}:
        return rrf([dense, lexical])
    raise ValueError(f"Unknown retrieval strategy: {strategy}")

def index_key(model, chunks, digests):
    pairs = sorted((c.id, digest) for c, digest in zip(chunks, digests, strict=True))
    encoded = json.dumps(["cosine-v1", model, pairs], separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


class Retriever:
    def __init__(self, db=config.DB, embed_model=config.EMBED_MODEL, rerank_model=config.RERANK_MODEL):
        self.db = db
        self.chunks = {c.id:c for c in load_chunks(db)}
        self.embed_model = embed_model
        self.rerank_model = rerank_model
        self.strategy = os.getenv("CAMPUSAI_RETRIEVAL", "hybrid-rerank")
        if self.strategy not in STRATEGIES:
            raise ValueError("Invalid CAMPUSAI_RETRIEVAL")
        self.encoder = self.reranker = self.index = None

    def _ensure_index(self):
        if self.index is not None:
            return
        from sentence_transformers import SentenceTransformer
        from qdrant_client import QdrantClient, models
        self.encoder = SentenceTransformer(self.embed_model, device="cpu", trust_remote_code=False)
        chunks = list(self.chunks.values())
        texts = [retrieval_text(c.text) for c in chunks]
        digests = [hashlib.sha256(text.encode()).hexdigest() for text in texts]
        # Only the app opts into a persistent local store. Benchmarks can
        # run concurrently without taking the single-writer lock.
        root = os.getenv("CAMPUSAI_INDEX_DIR")
        if root:
            key = index_key(self.embed_model, chunks, digests)
            index = QdrantClient(path=str(Path(root) / key), force_disable_check_same_thread=True)
            try:
                if index.collection_exists("chunks"):
                    if index.count("chunks", exact=True).count == len(chunks):
                        self.index = index
                        return
                    # Only a partial write for this exact fingerprint can remain.
                    index.delete_collection("chunks")
            except Exception:
                index.close()
                raise
        else:
            index = QdrantClient(":memory:")
        try:
            cached = {}
            with closing(connect(self.db)) as conn, conn:
                for digest, vec in conn.execute("SELECT digest,vector FROM embeddings WHERE model=?", (self.embed_model,)):
                    cached[digest] = json.loads(vec)
                missing = {d:text for d,text in zip(digests,texts) if d not in cached}
                if missing:
                    vectors = self.encoder.encode(list(missing.values()), normalize_embeddings=True, show_progress_bar=False).tolist()
                    for digest, vector in zip(missing,vectors):
                        cached[digest] = vector
                    conn.executemany("INSERT OR REPLACE INTO embeddings VALUES (?,?,?)", [(self.embed_model,d,json.dumps(cached[d])) for d in missing])
            index.create_collection("chunks", vectors_config=models.VectorParams(size=len(cached[digests[0]]), distance=models.Distance.COSINE))
            index.upsert("chunks", [models.PointStruct(id=c.id, vector=cached[d]) for c,d in zip(chunks,digests)])
        except Exception:
            index.close()
            raise
        self.index = index

    def search(self, request, query=None, limit=5):
        candidates = [c for c in self.chunks.values() if applicable(c.document, request)]
        if not candidates:
            return []
        query = query or request.question
        from .clauses import clause_candidates
        candidates = clause_candidates(request, candidates)
        if not candidates:
            return []
        dense, lexical = [], []
        if self.strategy != "bm25":
            from qdrant_client import models
            self._ensure_index()
            prefix = "Represent this sentence for searching relevant passages: " if "bge-small-en" in self.embed_model else ""
            vector = self.encoder.encode(prefix + query, normalize_embeddings=True).tolist()
            hits = self.index.query_points("chunks", query=vector,
                query_filter=models.Filter(must=[models.HasIdCondition(has_id=[c.id for c in candidates])]),
                limit=min(20,len(candidates)), score_threshold=config.MIN_DENSE).points
            dense = [str(hit.id) for hit in hits]
        if self.strategy != "dense":
            from .baseline import LexicalRetriever
            # Share exactly the same BM25 ranking across baseline and hybrid ablations.
            lexical = [c.id for c in LexicalRetriever.rank(candidates, query, limit=20)]
        fused = select_rankings(dense, lexical, self.strategy)[:12]
        if fused and self.strategy == "hybrid-rerank" and self.rerank_model:
            from sentence_transformers import CrossEncoder
            if self.reranker is None:
                self.reranker = CrossEncoder(self.rerank_model, device="cpu", trust_remote_code=False)
            scores = self.reranker.predict([(query,retrieval_text(self.chunks[cid].text)) for cid in fused])
            fused = [cid for _,cid in sorted(zip(scores,fused), key=lambda x:-float(x[0]))]
        return [self.chunks[cid] for cid in fused[:limit]]
