"""Unit tests for vector/embed.py"""
import unittest
import numpy as np
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vector.embed import get_model, encode


class TestEmbed(unittest.TestCase):
    """Test embedding functionality"""
    
    def test_get_model_returns_model(self):
        """Test that get_model returns a SentenceTransformer model"""
        model = get_model()
        self.assertIsNotNone(model)
        self.assertTrue(hasattr(model, 'encode'))
    
    def test_get_model_singleton(self):
        """Test that get_model returns same instance (singleton pattern)"""
        model1 = get_model()
        model2 = get_model()
        self.assertIs(model1, model2)
    
    def test_encode_single_text(self):
        """Test encoding a single text"""
        texts = ["Hello world"]
        embeddings = encode(texts)
        
        self.assertIsInstance(embeddings, np.ndarray)
        self.assertEqual(embeddings.shape[0], 1)
        self.assertEqual(embeddings.shape[1], 384)  # all-MiniLM-L6-v2 dimension
    
    def test_encode_multiple_texts(self):
        """Test encoding multiple texts"""
        texts = ["Hello world", "Machine learning", "Python programming"]
        embeddings = encode(texts)
        
        self.assertIsInstance(embeddings, np.ndarray)
        self.assertEqual(embeddings.shape[0], 3)
        self.assertEqual(embeddings.shape[1], 384)
    
    def test_encode_normalized(self):
        """Test that embeddings are normalized (for cosine similarity)"""
        texts = ["Test normalization"]
        embeddings = encode(texts)
        
        # Check L2 norm is approximately 1
        norm = np.linalg.norm(embeddings[0])
        self.assertAlmostEqual(norm, 1.0, places=5)
    
    def test_encode_similarity(self):
        """Test that similar texts have higher cosine similarity"""
        texts = [
            "Machine learning is a subset of AI",
            "ML is part of artificial intelligence",
            "The weather is sunny today"
        ]
        embeddings = encode(texts)
        
        # Cosine similarity between first two (similar)
        sim_similar = np.dot(embeddings[0], embeddings[1])
        
        # Cosine similarity between first and third (different)
        sim_different = np.dot(embeddings[0], embeddings[2])
        
        # Similar texts should have higher similarity
        self.assertGreater(sim_similar, sim_different)
    
    def test_encode_empty_list(self):
        """Test encoding empty list"""
        texts = []
        embeddings = encode(texts)
        
        self.assertIsInstance(embeddings, np.ndarray)
        self.assertEqual(embeddings.shape[0], 0)


if __name__ == '__main__':
    unittest.main()
