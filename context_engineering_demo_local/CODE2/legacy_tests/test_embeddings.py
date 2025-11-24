"""Test if embeddings are being stored correctly"""
from vector.embed import encode
import numpy as np

# Create test embeddings
text1 = "machine learning"
text2 = "machine learning"  # Identical
text3 = "cooking recipes"  # Different

emb1 = encode([text1])[0]
emb2 = encode([text2])[0]
emb3 = encode([text3])[0]

print("\n=== Embedding Test ===\n")
print(f"Text 1: '{text1}'")
print(f"Text 2: '{text2}' (same)")
print(f"Text 3: '{text3}' (different)")

# Manual cosine similarity
def cosine_sim(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

sim_1_2 = cosine_sim(emb1, emb2)
sim_1_3 = cosine_sim(emb1, emb3)

print(f"\nDirect cosine similarity:")
print(f"  text1 vs text2 (identical): {sim_1_2:.6f}")
print(f"  text1 vs text3 (different): {sim_1_3:.6f}")

# Convert to Milvus cosine distance
dist_1_2 = 1 - sim_1_2
dist_1_3 = 1 - sim_1_3

print(f"\nMilvus cosine distance (1 - similarity):")
print(f"  text1 vs text2 (identical): {dist_1_2:.6f}")
print(f"  text1 vs text3 (different): {dist_1_3:.6f}")

print(f"\nExpected behavior:")
print(f"  Identical texts should have distance ≈ 0.0")
print(f"  Different texts should have distance > 0.5")

if dist_1_2 < 0.01:
    print(f"\n✓ Embeddings are working correctly!")
else:
    print(f"\n❌ Problem with embeddings - identical texts have distance {dist_1_2:.6f}")

# Check normalization
print(f"\nEmbedding norms (should be ≈ 1.0 if normalized):")
print(f"  emb1: {np.linalg.norm(emb1):.6f}")
print(f"  emb2: {np.linalg.norm(emb2):.6f}")
print(f"  emb3: {np.linalg.norm(emb3):.6f}")
