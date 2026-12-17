import hashlib
import json
import re
import sqlite3
import uuid
from contextlib import closing
from pathlib import Path
from .models import Ask, Chunk, Document

def connect(db: Path):
    db.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db, timeout=30)
    conn.execute("PRAGMA foreign_keys=ON")
    conn.executescript("""
      CREATE TABLE IF NOT EXISTS documents (key TEXT PRIMARY KEY, metadata TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS chunks (id TEXT PRIMARY KEY, doc_key TEXT NOT NULL REFERENCES documents(key), data TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS embeddings (model TEXT NOT NULL, digest TEXT NOT NULL, vector TEXT NOT NULL, PRIMARY KEY(model,digest));
    """)
    return conn

def pages(path: Path):
    if path.suffix.lower() == ".pdf":
        from pypdf import PdfReader
        reader=PdfReader(path)
        if reader.is_encrypted or len(reader.pages)>500:
            raise ValueError("Encrypted or oversized PDF; maximum 500 pages")
        for i, page in enumerate(reader.pages, 1):
            yield i, page.extract_text() or ""
    elif path.suffix.lower() in {".txt", ".md"}:
        yield 1, path.read_text(encoding="utf-8")
    else:
        raise ValueError(f"Unsupported type: {path.suffix}")

def split_text(text, size=160, overlap=30):
    if not 0 <= overlap < size:
        raise ValueError("Require 0 <= overlap < size")
    words = re.findall(r"\S+", text)
    start = 0
    while start < len(words):
        end = min(start + size, len(words))
        yield " ".join(words[start:end])
        if end == len(words):
            break
        start = end - overlap

def ingest(manifest: Path, db: Path):
    docs = [Document.model_validate(x) for x in json.loads(manifest.read_text(encoding="utf-8"))["documents"]]
    if not docs or len({d.key for d in docs}) != len(docs):
        raise ValueError("Require unique, nonempty document id/version pairs")
    for i,a in enumerate(docs):
        for b in docs[i+1:]:
            if (a.id,a.status)!=(b.id,b.status):
                continue
            scheme_overlap = a.scheme == b.scheme or "all" in (a.scheme,b.scheme)
            sem_overlap = a.semester == b.semester or None in (a.semester,b.semester)
            dates_overlap = (a.effective_to is None or b.effective_from<a.effective_to) and (b.effective_to is None or a.effective_from<b.effective_to)
            if scheme_overlap and sem_overlap and dates_overlap:
                raise ValueError(f"Overlapping versions: {a.key}, {b.key}")
    chunks = []
    root = manifest.resolve().parent
    for d in docs:
        path = (root/d.path).resolve()
        if not path.is_relative_to(root):
            raise ValueError(f"Path escapes manifest directory: {d.path}")
        if not path.is_file():
            raise FileNotFoundError(path)
        if path.stat().st_size>30*1024*1024:
            raise ValueError(f"Document exceeds 30 MiB: {d.key}")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if d.sha256 and digest != d.sha256.lower():
            raise ValueError(f"Checksum mismatch: {d.key}")
        count=0
        for page,text in pages(path):
            parts=list(split_text(text))
            if d.status=="research":
                from .clauses import research_page_parts
                parts=list(dict.fromkeys([*parts,*research_page_parts(text)]))
            for ordinal,part in enumerate(parts):
                cid=str(uuid.uuid5(uuid.NAMESPACE_URL,f"campusai:{d.key}:{digest}:{page}:{ordinal}:{hashlib.sha256(part.encode()).hexdigest()}"))
                chunks.append(Chunk(id=cid,document=d,page=page,ordinal=ordinal,text=part))
                count+=1
        if not count:
            raise ValueError(f"No extractable text: {d.key}; OCR scanned PDFs first")
    with closing(connect(db)) as conn, conn:
        conn.execute("DELETE FROM chunks")
        conn.execute("DELETE FROM documents")
        conn.executemany("INSERT INTO documents VALUES (?,?)",[(d.key,d.model_dump_json()) for d in docs])
        conn.executemany("INSERT INTO chunks VALUES (?,?,?)",[(c.id,c.document.key,c.model_dump_json()) for c in chunks])
    return {"documents":len(docs),"chunks":len(chunks)}

def load_chunks(db: Path):
    with closing(connect(db)) as conn:
        return [Chunk.model_validate_json(r[0]) for r in conn.execute("SELECT data FROM chunks ORDER BY id")]

def applicable(doc: Document, request: Ask):
    return (doc.status==request.mode and doc.scheme in ("all",request.scheme)
        and (doc.semester is None or doc.semester==request.semester)
        and doc.effective_from<=request.as_of
        and (doc.effective_to is None or request.as_of<doc.effective_to))
