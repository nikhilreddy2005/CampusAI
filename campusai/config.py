import os
from pathlib import Path

DB = Path(os.getenv("CAMPUSAI_DB", ".local/catalog.sqlite3"))
EMBED_MODEL = os.getenv("CAMPUSAI_EMBED_MODEL", "BAAI/bge-small-en-v1.5")
RERANK_MODEL = os.getenv("CAMPUSAI_RERANK_MODEL", "cross-encoder/ms-marco-MiniLM-L-6-v2")
OLLAMA_URL = os.getenv("CAMPUSAI_OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
LLM = os.getenv("CAMPUSAI_LLM", "qwen2.5:1.5b")
MIN_DENSE = float(os.getenv("CAMPUSAI_MIN_DENSE", "0.45"))
