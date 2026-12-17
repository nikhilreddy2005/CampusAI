# Architecture

SQLite holds document versions, chunks and embedding cache. Qdrant Local reconstructs an in-memory index from cached embeddings at first retrieval. Metadata filters enforce trust mode, scheme, semester and effective date before ranking. Unspecified semester excludes semester-specific sources.

Page-aware chunking uses 160 whitespace-separated words and 30-word overlap. BM25 and cosine retrieval feed reciprocal rank fusion, followed by optional cross-encoder reranking. Generation uses a local Ollama model and structured claims with exact quotes and chunk IDs. Quote validation establishes provenance, not entailment: a paraphrase may still be wrong. Corrective RAG allows one query rewrite, preserving filters.

Configuration environment variables:
- CAMPUSAI_DB: .local/catalog.sqlite3
- CAMPUSAI_EMBED_MODEL: BAAI/bge-small-en-v1.5
- CAMPUSAI_RERANK_MODEL: cross-encoder/ms-marco-MiniLM-L-6-v2 (empty disables reranker)
- CAMPUSAI_OLLAMA_URL: http://127.0.0.1:11434
- CAMPUSAI_LLM: qwen2.5:1.5b
- CAMPUSAI_MIN_DENSE: 0.45 (untuned baseline)
- CAMPUSAI_API: http://127.0.0.1:8000

The first retrieval downloads embedding/reranking models. CPU-first, loopback-only, single-process design. No public hosting, authentication or multi-user isolation. Dependency ranges are not a validated lockfile. Real corpus verification, hardware testing, semantic entailment checks, table extraction and larger benchmark remain open.
