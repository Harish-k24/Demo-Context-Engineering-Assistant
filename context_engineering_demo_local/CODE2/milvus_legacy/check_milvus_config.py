"""Check Milvus collection configuration"""
from pymilvus import Collection
from vector.milvus_store import ensure_collection

coll = ensure_collection()

print("\n=== Milvus Collection Configuration ===\n")
print(f"Collection name: {coll.name}")
print(f"Number of entities: {coll.num_entities}")

print("\nSchema fields:")
for field in coll.schema.fields:
    print(f"  - {field.name}: {field.dtype}")

print("\nIndexes:")
for idx in coll.indexes:
    print(f"  Field: {idx.field_name}")
    print(f"  Params: {idx.params}")
    print()

print("Expected configuration:")
print("  metric_type: COSINE")
print("  index_type: IVF_FLAT")
