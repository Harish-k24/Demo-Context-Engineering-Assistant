"""Unit tests for agents/filter_agent.py"""
import unittest
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.filter_agent import filter_context


class TestFilterAgent(unittest.TestCase):
    """Test context filtering functionality"""
    
    def test_filter_empty_list(self):
        """Test filtering empty chunk list"""
        result = filter_context([])
        self.assertEqual(result, [])
    
    def test_filter_removes_duplicates(self):
        """Test that duplicate chunks are removed"""
        chunks = [
            {"text": "Same content", "source": "doc1.md", "score": 0.9},
            {"text": "Same content", "source": "doc2.md", "score": 0.8},
            {"text": "Different content", "source": "doc3.md", "score": 0.7}
        ]
        
        result = filter_context(chunks, top_k=10)
        
        # Should keep only 2 chunks (duplicate removed)
        self.assertEqual(len(result), 2)
    
    def test_filter_prioritizes_local_content(self):
        """Test that local content is prioritized over web/arxiv"""
        chunks = [
            {"text": "Web result", "source": "web:realtime", "score": 0.5},
            {"text": "Local doc", "source": "doc:test.md", "score": 0.5},
            {"text": "ArXiv result", "source": "arxiv:realtime", "score": 0.5}
        ]
        
        result = filter_context(chunks, top_k=3)
        
        # Local doc should be first (gets +0.15 bonus)
        self.assertEqual(result[0]["source"], "doc:test.md")
    
    def test_filter_respects_topk(self):
        """Test that filter returns only top K results"""
        chunks = [
            {"text": f"Content {i}", "source": f"doc{i}.md", "score": 1.0 - i * 0.1}
            for i in range(10)
        ]
        
        result = filter_context(chunks, top_k=5)
        
        self.assertEqual(len(result), 5)
    
    def test_filter_sorts_by_priority_score(self):
        """Test that results are sorted by priority score"""
        chunks = [
            {"text": "Low score local", "source": "doc:low.md", "score": 0.3},
            {"text": "High score web", "source": "web:realtime", "score": 0.9},
            {"text": "Medium score local", "source": "doc:med.md", "score": 0.6}
        ]
        
        result = filter_context(chunks, top_k=3)
        
        # First should be high score web (0.9)
        # Second should be medium local (0.6 + 0.15 = 0.75)
        # Third should be low local (0.3 + 0.15 = 0.45)
        self.assertEqual(result[0]["source"], "web:realtime")
        self.assertEqual(result[1]["source"], "doc:med.md")
        self.assertEqual(result[2]["source"], "doc:low.md")
    
    def test_filter_handles_missing_score(self):
        """Test that filter handles chunks without score field"""
        chunks = [
            {"text": "No score", "source": "doc.md"},
            {"text": "Has score", "source": "doc2.md", "score": 0.8}
        ]
        
        # Should not raise error
        result = filter_context(chunks, top_k=2)
        self.assertEqual(len(result), 2)
    
    def test_filter_handles_missing_source(self):
        """Test that filter handles chunks without source field"""
        chunks = [
            {"text": "No source", "score": 0.7},
            {"text": "Has source", "source": "doc.md", "score": 0.8}
        ]
        
        # Should not raise error
        result = filter_context(chunks, top_k=2)
        self.assertEqual(len(result), 2)
    
    def test_filter_local_bonus_calculation(self):
        """Test that local content gets +0.15 bonus correctly"""
        chunks = [
            {"text": "Local", "source": "doc:test.md", "score": 0.5},
            {"text": "Web", "source": "web:realtime", "score": 0.6}
        ]
        
        result = filter_context(chunks, top_k=2)
        
        # Local (0.5 + 0.15 = 0.65) should beat web (0.6)
        self.assertEqual(result[0]["source"], "doc:test.md")
    
    def test_filter_arxiv_auto_not_prioritized(self):
        """Test that arxiv:auto is treated like realtime (no bonus)"""
        chunks = [
            {"text": "ArXiv auto", "source": "arxiv:auto", "score": 0.5},
            {"text": "Local", "source": "doc:test.md", "score": 0.4}
        ]
        
        result = filter_context(chunks, top_k=2)
        
        # Local (0.4 + 0.15 = 0.55) should beat arxiv auto (0.5)
        self.assertEqual(result[0]["source"], "doc:test.md")


if __name__ == '__main__':
    unittest.main()
