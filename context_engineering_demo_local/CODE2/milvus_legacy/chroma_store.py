# vector/chroma_store.py
"""ChromaDB vector store - simpler alternative to Milvus"""
import chromadb
from chromadb.config import Settings
import os
import numpy as np

PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
COLLECTION_NAME = "ce_chunks"

_client = None
_collection = None

def get_client():
    global _client
    if _client is None:
        _client = chromadb.Client(Settings(
            persist_directory=PERSIST_DIR,
            anonymized_telemetry=False
        ))
    return _client

def ensure_collection():
    global _collection
    if _collection is None:
        client = get_client()
        try:
            _collection = client.get_collection(COLLECTION_NAME)
        except:
            _collection = client.create_collection(
                name=COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"}  # Use cosine similarity
            )
    return _collection

def upsert(chunks: list[dict], embeddings: np.ndarray):
    """Insert chunks with embeddings into ChromaDB"""
    collection = ensure_collection()
    
    ids = [f"chunk_{i}" for i in range(len(chunks))]
    texts = [c["text"] for c in chunks]
    sources = [c["source"] for c in chunks]
    
    # ChromaDB expects list of lists for embeddings
    emb_list = embeddings.tolist()
    
    collection.add(
        ids=ids,
        embeddings=emb_list,
        documents=texts,
        metadatas=[{"source": src} for src in sources]
    )
    
    print(f"✓ Inserted {len(chunks)} chunks into ChromaDB")

def search(query_vec: np.ndarray, topk=8):
    """Search for similar vectors"""
    collection = ensure_collection()
    
    results = collection.query(
        query_embeddings=[query_vec.tolist()],
        n_results=topk
    )
    
    hits = []
    if results['ids'] and len(results['ids'][0]) > 0:
        for i in range(len(results['ids'][0])):
            # ChromaDB returns cosine similarity (higher = more similar)
            # Distance is 1 - similarity, so convert back
            distance = results['distances'][0][i]
            similarity = 1.0 - distance
            
            hits.append({
                "text": results['documents'][0][i],
                "source": results['metadatas'][0][i]['source'],
                "score": similarity
            })
    
    return hits

def clear_collection():
    """Clear all data from collection"""
    global _collection
    client = get_client()
    try:
        client.delete_collection(COLLECTION_NAME)
        print(f"✓ Deleted collection {COLLECTION_NAME}")
    except:
        pass
    _collection = None
    ensure_collection()
    print(f"✓ Created fresh collection {COLLECTION_NAME}")
