"""Unit tests for vector/faiss_store.py"""
import unittest
import numpy as np
import os
import sys
import shutil
from pathlib import Path
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vector import faiss_store
from vector.embed import encode


class TestFAISSStore(unittest.TestCase):
    """Test FAISS vector store functionality"""
    
    @classmethod
    def setUpClass(cls):
        """Set up test environment"""
        # Use a test-specific index directory
        cls.original_index_dir = faiss_store.INDEX_DIR
        cls.test_index_dir = Path("./test_faiss_db")
        faiss_store.INDEX_DIR = cls.test_index_dir
        faiss_store.INDEX_FILE = cls.test_index_dir / "index.faiss"
        faiss_store.METADATA_FILE = cls.test_index_dir / "metadata.pkl"
    
    def setUp(self):
        """Clean up before each test"""
        self.cleanup_test_index()
        # Reset global variables
        faiss_store._index = None
        faiss_store._metadata = None
    
    def tearDown(self):
        """Clean up after each test"""
        self.cleanup_test_index()
    
    @classmethod
    def tearDownClass(cls):
        """Restore original settings"""
        faiss_store.INDEX_DIR = cls.original_index_dir
        faiss_store.INDEX_FILE = cls.original_index_dir / "index.faiss"
        faiss_store.METADATA_FILE = cls.original_index_dir / "metadata.pkl"
    
    def cleanup_test_index(self):
        """Remove test index directory"""
        if self.test_index_dir.exists():
            shutil.rmtree(self.test_index_dir)
    
    def test_ensure_index_creates_new(self):
        """Test that ensure_index creates a new index if none exists"""
        index, metadata = faiss_store.ensure_index()
        
        self.assertIsNotNone(index)
        self.assertIsNotNone(metadata)
        self.assertEqual(index.ntotal, 0)
        self.assertIn("texts", metadata)
        self.assertIn("sources", metadata)
    
    def test_upsert_and_search(self):
        """Test upserting and searching vectors"""
        # Create test chunks
        chunks = [
            {"text": "Machine learning is amazing", "source": "test1.md"},
            {"text": "Deep learning uses neural networks", "source": "test2.md"},
            {"text": "Python is a programming language", "source": "test3.md"}
        ]
        
        # Encode and upsert
        embeddings = encode([c["text"] for c in chunks])
        faiss_store.upsert(chunks, embeddings)
        
        # Verify insertion
        index, metadata = faiss_store.ensure_index()
        self.assertEqual(index.ntotal, 3)
        self.assertEqual(len(metadata["texts"]), 3)
        
        # Search for similar content
        query = "What is machine learning?"
        query_vec = encode([query])[0]
        results = faiss_store.search(query_vec, topk=2)
        
        self.assertEqual(len(results), 2)
        self.assertIn("Machine learning", results[0]["text"])
        self.assertGreater(results[0]["score"], 0.3)
    
    def test_upsert_with_temporary_flag(self):
        """Test upserting with temporary flag"""
        chunks = [{"text": "Temporary content", "source": "arxiv:auto"}]
        embeddings = encode([c["text"] for c in chunks])
        
        faiss_store.upsert(chunks, embeddings, query_id="test_query", is_temporary=True)
        
        index, metadata = faiss_store.ensure_index()
        self.assertTrue(metadata["is_temporary"][0])
        self.assertEqual(metadata["query_ids"][0], "test_query")
    
    def test_search_exclude_temporary(self):
        """Test searching with temporary content exclusion"""
        # Add permanent content
        perm_chunks = [{"text": "Permanent content", "source": "doc.md"}]
        perm_emb = encode([c["text"] for c in perm_chunks])
        faiss_store.upsert(perm_chunks, perm_emb, is_temporary=False)
        
        # Add temporary content
        temp_chunks = [{"text": "Temporary arXiv content", "source": "arxiv:auto"}]
        temp_emb = encode([c["text"] for c in temp_chunks])
        faiss_store.upsert(temp_chunks, temp_emb, is_temporary=True)
        
        # Search excluding temporary
        query_vec = encode(["content"])[0]
        results = faiss_store.search(query_vec, topk=10, exclude_temporary=True)
        
        # Should only return permanent content
        self.assertEqual(len(results), 1)
        self.assertIn("Permanent", results[0]["text"])
    
    def test_get_index_stats(self):
        """Test getting index statistics"""
        # Add mixed content
        perm_chunks = [
            {"text": "Permanent 1", "source": "doc1.md"},
            {"text": "Permanent 2", "source": "doc2.md"}
        ]
        temp_chunks = [{"text": "Temporary 1", "source": "arxiv:auto"}]
        
        perm_emb = encode([c["text"] for c in perm_chunks])
        temp_emb = encode([c["text"] for c in temp_chunks])
        
        faiss_store.upsert(perm_chunks, perm_emb, is_temporary=False)
        faiss_store.upsert(temp_chunks, temp_emb, is_temporary=True)
        
        stats = faiss_store.get_index_stats()
        
        self.assertEqual(stats["total_vectors"], 3)
        self.assertEqual(stats["permanent_chunks"], 2)
        self.assertEqual(stats["temporary_chunks"], 1)
        self.assertIn("doc1.md", stats["sources"])
    
    def test_clear_index(self):
        """Test clearing the index"""
        # Add some content
        chunks = [{"text": "Test", "source": "test.md"}]
        embeddings = encode([c["text"] for c in chunks])
        faiss_store.upsert(chunks, embeddings)
        
        # Clear
        faiss_store.clear_index()
        
        # Verify empty
        index, metadata = faiss_store.ensure_index()
        self.assertEqual(index.ntotal, 0)
        self.assertEqual(len(metadata["texts"]), 0)
    
    def test_search_returns_sorted_by_score(self):
        """Test that search results are sorted by score (highest first)"""
        chunks = [
            {"text": "Machine learning and AI", "source": "test1.md"},
            {"text": "The weather is nice", "source": "test2.md"},
            {"text": "Artificial intelligence and ML", "source": "test3.md"}
        ]
        
        embeddings = encode([c["text"] for c in chunks])
        faiss_store.upsert(chunks, embeddings)
        
        query_vec = encode(["machine learning"])[0]
        results = faiss_store.search(query_vec, topk=3)
        
        # Verify sorted descending by score
        for i in range(len(results) - 1):
            self.assertGreaterEqual(results[i]["score"], results[i + 1]["score"])
    
    def test_search_empty_index(self):
        """Test searching an empty index"""
        faiss_store.ensure_index()
        query_vec = encode(["test query"])[0]
        results = faiss_store.search(query_vec, topk=5)
        
        self.assertEqual(len(results), 0)
    
    def test_normalization(self):
        """Test that vectors are normalized for cosine similarity"""
        chunks = [{"text": "Test normalization", "source": "test.md"}]
        embeddings = encode([c["text"] for c in chunks])
        
        faiss_store.upsert(chunks, embeddings)
        
        # Query with same text should return score ~1.0
        query_vec = encode(["Test normalization"])[0]
        results = faiss_store.search(query_vec, topk=1)
        
        self.assertEqual(len(results), 1)
        self.assertAlmostEqual(results[0]["score"], 1.0, places=2)


if __name__ == '__main__':
    unittest.main()
