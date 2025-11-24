"""Drop and recreate Milvus collection from scratch"""
from pymilvus import utility
from vector.milvus_store import connect, COLL, ensure_collection
from orchestrate import build_index

print("\n=== Dropping old collection ===")
connect()

if utility.has_collection(COLL):
    utility.drop_collection(COLL)
    print(f"✓ Dropped collection '{COLL}'")
else:
    print(f"Collection '{COLL}' doesn't exist")

print("\n=== Creating fresh collection ===")
coll = ensure_collection()
print(f"✓ Created collection '{COLL}'")
print(f"  Entities: {coll.num_entities}")

print("\n=== Rebuilding index ===")
build_index("data/docs", urls=None, arxiv_query="machine learning")

print("\n=== Verifying ===")
coll = ensure_collection()
print(f"✓ Final entity count: {coll.num_entities}")
print("\nDone! Collection recreated with fresh data.")
