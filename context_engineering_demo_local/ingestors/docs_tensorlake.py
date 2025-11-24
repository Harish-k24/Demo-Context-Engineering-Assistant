# ingestors/docs_tensorlake.py
# Tensorlake hook for document ingestion; using simple chunking fallback
from pathlib import Path

def read_docs(folder: str):
    chunks = []
    # Process both .md and .txt files
    for pattern in ["**/*.md", "**/*.txt"]:
        for p in Path(folder).glob(pattern):
            try:
                text = p.read_text(encoding="utf-8")
                chunks += [{"text": t, "source": f"doc:{p.name}"} for t in _chunk(text)]
                print(f"Indexed: {p.name} ({len(_chunk(text))} chunks)")
            except Exception as e:
                print(f"Warning: Could not read {p.name}: {e}")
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
