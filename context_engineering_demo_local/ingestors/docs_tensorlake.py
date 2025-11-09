# ingestors/docs_tensorlake.py
# Tensorlake hook for document ingestion; using simple chunking fallback
from pathlib import Path

def read_docs(folder: str):
    chunks = []
    for p in Path(folder).glob("**/*.md"):
        text = p.read_text(encoding="utf-8")
        chunks += [{"text": t, "source": f"doc:{p.name}"} for t in _chunk(text)]
    return chunks

def _chunk(t, size=800):
    words = t.split()
    out = []
    buf = []
    for w in words:
        if sum(len(x) + 1 for x in buf) + len(w) > size:
            out.append(" ".join(buf))
            buf = [w]
        else:
            buf.append(w)
    if buf:
        out.append(" ".join(buf))
    return out
