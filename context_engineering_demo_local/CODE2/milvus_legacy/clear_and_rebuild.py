"""Clear Milvus collection and rebuild with fresh index"""
from vector.milvus_store import ensure_collection

try:
    print("Clearing Milvus collection...")
    collection = ensure_collection()
    
    # Delete all entities
    expr = "id >= 0"
    collection.delete(expr)
    collection.flush()
    print("✅ Milvus collection cleared!")
    
    # Rebuild index from local docs
    print("\nRebuilding index from local documents...")
    from orchestrate import build_index
    build_index("data/docs", urls=None, arxiv_query="machine learning")
    print("✅ Index rebuilt!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
