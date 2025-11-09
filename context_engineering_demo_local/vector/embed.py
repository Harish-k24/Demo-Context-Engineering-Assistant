# vector/embed.py
from sentence_transformers import SentenceTransformer
import numpy as np
import os

_model = None

def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2"))
    return _model

def encode(texts: list[str]) -> np.ndarray:
    m = get_model()
    return m.encode(texts, normalize_embeddings=True)
