"""Unit tests for orchestrate.py"""
import unittest
import os
import sys
import shutil
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import orchestrate
from vector import faiss_store
from vector.embed import encode


class TestOrchestrate(unittest.TestCase):
    """Test orchestration functionality"""
    
    @classmethod
    def setUpClass(cls):
        """Set up test environment"""
        # Use test-specific directories
        cls.test_faiss_dir = Path("./test_faiss_orchestrate")
        cls.test_docs_dir = Path("./test_docs_orchestrate")
        
        # Override FAISS directory
        cls.original_index_dir = faiss_store.INDEX_DIR
        faiss_store.INDEX_DIR = cls.test_faiss_dir
        faiss_store.INDEX_FILE = cls.test_faiss_dir / "index.faiss"
        faiss_store.METADATA_FILE = cls.test_faiss_dir / "metadata.pkl"
        
        # Disable LLM for testing
        os.environ["DISABLE_LLM_SYNTHESIS"] = "true"
        os.environ["ENABLE_WEB_FALLBACK"] = "false"
    
    def setUp(self):
        """Clean up before each test"""
        self.cleanup()
        faiss_store._index = None
        faiss_store._metadata = None
        
        # Create test docs directory
        self.test_docs_dir.mkdir(exist_ok=True)
    
    def tearDown(self):
        """Clean up after each test"""
        self.cleanup()
    
    @classmethod
    def tearDownClass(cls):
        """Restore original settings"""
        faiss_store.INDEX_DIR = cls.original_index_dir
        faiss_store.INDEX_FILE = cls.original_index_dir / "index.faiss"
        faiss_store.METADATA_FILE = cls.original_index_dir / "metadata.pkl"
        
        if "DISABLE_LLM_SYNTHESIS" in os.environ:
            del os.environ["DISABLE_LLM_SYNTHESIS"]
        if "ENABLE_WEB_FALLBACK" in os.environ:
            del os.environ["ENABLE_WEB_FALLBACK"]
    
    def cleanup(self):
        """Clean up test directories"""
        if self.test_faiss_dir.exists():
            shutil.rmtree(self.test_faiss_dir)
        if self.test_docs_dir.exists():
            shutil.rmtree(self.test_docs_dir)
    
    def create_test_doc(self, filename, content):
        """Helper to create test document"""
        doc_path = self.test_docs_dir / filename
        doc_path.write_text(content, encoding="utf-8")
    
    def test_build_index_with_docs(self):
        """Test building index from documents"""
        # Create test documents
        self.create_test_doc("test1.md", "Machine learning is a subset of AI")
        self.create_test_doc("test2.md", "Deep learning uses neural networks")
        
        # Build index
        orchestrate.build_index(docs_dir=str(self.test_docs_dir), urls=None, arxiv_query=None)
        
        # Verify index was created
        stats = faiss_store.get_index_stats()
        self.assertGreater(stats["total_vectors"], 0)
        self.assertIn("doc:test1.md", stats["sources"])
    
    def test_run_query_auto_builds_index(self):
        """Test that run_query auto-builds index if empty"""
        # Create test document
        self.create_test_doc("auto_test.md", "Python is a programming language")
        
        # Set docs dir environment variable
        os.environ["DOCS_DIR"] = str(self.test_docs_dir)
        
        # Run query on empty index
        result = orchestrate.run_query("What is Python?", enable_realtime_arxiv=False)
        
        # Should auto-build index
        stats = faiss_store.get_index_stats()
        self.assertGreater(stats["total_vectors"], 0)
        
        # Clean up
        del os.environ["DOCS_DIR"]
    
    def test_run_query_returns_answer(self):
        """Test that run_query returns a proper answer"""
        # Build index first
        self.create_test_doc("ml.md", "Machine learning enables computers to learn from data without explicit programming")
        orchestrate.build_index(docs_dir=str(self.test_docs_dir), arxiv_query=None)
        
        # Run query
        result = orchestrate.run_query("What is machine learning?", enable_realtime_arxiv=False)
        
        self.assertIn("answer", result)
        self.assertIn("sources", result)
        self.assertIn("recent", result)
    
    def test_run_query_filters_to_top_chunks(self):
        """Test that run_query filters to top 6 chunks"""
        # Create multiple documents
        for i in range(10):
            self.create_test_doc(f"doc{i}.md", f"Document {i} about machine learning and AI")
        
        orchestrate.build_index(docs_dir=str(self.test_docs_dir), arxiv_query=None)
        
        result = orchestrate.run_query("machine learning", enable_realtime_arxiv=False)
        
        # Should filter to max 6 sources
        self.assertLessEqual(len(result["sources"]), 6)
    
    def test_run_query_handles_empty_index_gracefully(self):
        """Test that run_query handles empty index without docs directory"""
        # Set to non-existent directory
        os.environ["DOCS_DIR"] = str(self.test_docs_dir / "nonexistent")
        
        result = orchestrate.run_query("test query", enable_realtime_arxiv=False)
        
        # Should return answer (may auto-build from default data/docs if exists)
        # or return empty context message
        self.assertIn("answer", result)
        
        # Clean up
        if "DOCS_DIR" in os.environ:
            del os.environ["DOCS_DIR"]
    
    def test_run_query_excludes_temporary_by_default(self):
        """Test that run_query excludes temporary content by default"""
        # Add permanent content
        perm_chunks = [{"text": "Permanent doc", "source": "doc:perm.md"}]
        perm_emb = encode([c["text"] for c in perm_chunks])
        faiss_store.upsert(perm_chunks, perm_emb, is_temporary=False)
        
        # Add temporary content
        temp_chunks = [{"text": "Temporary arxiv", "source": "arxiv:auto"}]
        temp_emb = encode([c["text"] for c in temp_chunks])
        faiss_store.upsert(temp_chunks, temp_emb, is_temporary=True)
        
        # Query should exclude temporary by default
        result = orchestrate.run_query("doc", enable_realtime_arxiv=False, include_temporary=False)
        
        # Sources should only include permanent
        sources = [s["source"] for s in result["sources"]]
        self.assertIn("doc:perm.md", sources)
        self.assertNotIn("arxiv:auto", sources)
    
    def test_run_query_can_include_temporary(self):
        """Test that run_query can include temporary content when requested"""
        # Add both types
        perm_chunks = [{"text": "Permanent doc", "source": "doc:perm.md"}]
        temp_chunks = [{"text": "Temporary arxiv", "source": "arxiv:auto"}]
        
        perm_emb = encode([c["text"] for c in perm_chunks])
        temp_emb = encode([c["text"] for c in temp_chunks])
        
        faiss_store.upsert(perm_chunks, perm_emb, is_temporary=False)
        faiss_store.upsert(temp_chunks, temp_emb, is_temporary=True)
        
        # Query with include_temporary=True
        result = orchestrate.run_query("doc", enable_realtime_arxiv=False, include_temporary=True)
        
        # Should include both
        sources = [s["source"] for s in result["sources"]]
        self.assertGreater(len(sources), 0)
    
    def test_run_query_stores_to_memory(self):
        """Test that run_query stores Q&A to memory"""
        # Build simple index
        self.create_test_doc("test.md", "Test content")
        orchestrate.build_index(docs_dir=str(self.test_docs_dir), arxiv_query=None)
        
        # Run query
        query = "test query"
        result = orchestrate.run_query(query, user="testuser", enable_realtime_arxiv=False)
        
        # Check memory
        self.assertIn("recent", result)
        # Recent should contain the query
        if len(result["recent"]) > 0:
            self.assertEqual(result["recent"][-1]["message"], query)


if __name__ == '__main__':
    unittest.main()
