# vector/milvus_store.py
import os
from pymilvus import connections, FieldSchema, CollectionSchema, DataType, Collection, utility

HOST = os.getenv("MILVUS_HOST", "127.0.0.1")
PORT = os.getenv("MILVUS_PORT", "19530")
COLL = os.getenv("MILVUS_COLLECTION", "ce_chunks")
DIM = 384  # all-MiniLM-L6-v2 embedding dimension

def connect():
    connections.connect("default", host=HOST, port=PORT)

def ensure_collection():
    connect()
    if utility.has_collection(COLL):
        return Collection(COLL)
    
    fields = [
        FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
        FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=4096),
        FieldSchema(name="source", dtype=DataType.VARCHAR, max_length=256),
        FieldSchema(name="emb", dtype=DataType.FLOAT_VECTOR, dim=DIM),
    ]
    
    coll = Collection(COLL, schema=CollectionSchema(fields, description="Context chunks"))
    coll.create_index("emb", {
        "index_type": "IVF_FLAT",
        "metric_type": "COSINE",
        "params": {"nlist": 1024}
    })
    return coll

def upsert(chunks: list[dict], embeddings):
    coll = ensure_collection()
    texts = [c["text"] for c in chunks]
    srcs = [c["source"] for c in chunks]
    coll.insert([texts, srcs, embeddings.tolist()])
    coll.flush()

def search(query_vec, topk=8):
    coll = ensure_collection()
    coll.load()
    res = coll.search(
        [query_vec.tolist()],
        "emb",
        param={"nprobe": 16},
        limit=topk,
        output_fields=["text", "source"]
    )
    
    hits = []
    for h in res[0]:
        hits.append({
            "text": h.entity.get("text"),
            "source": h.entity.get("source"),
            "score": float(1 - h.distance)
        })
    return hits
