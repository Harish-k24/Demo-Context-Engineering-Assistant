"""Debug script to check FAISS index contents"""
import requests

print("\n=== Checking Index Stats ===")
response = requests.post("http://localhost:8000/index", json={"docs_dir": "data/docs"})
print(f"Rebuild response: {response.json()}")

print("\n=== Testing Searches ===")
test_queries = [
    "HCL",
    "CEO",
    "Vijayakumar",
    "HCL Technologies CEO",
    "who is hcl ceo"
]

for query in test_queries:
    print(f"\n--- Query: '{query}' ---")
    response = requests.get(f"http://localhost:8000/ask?q={query}&user=test")
    data = response.json()
    sources = data.get('sources', [])
    
    if sources:
        for i, src in enumerate(sources[:3]):  # Show top 3
            print(f"  {i+1}. [{src['source']}] Score: {src['score']:.3f}")
    else:
        print("  No sources found!")
