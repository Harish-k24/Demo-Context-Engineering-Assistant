"""Unit tests for agents/synth_agent.py"""
import unittest
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.synth_agent import synthesize_answer


class TestSynthAgent(unittest.TestCase):
    """Test answer synthesis functionality"""
    
    def setUp(self):
        """Disable LLM for predictable testing"""
        os.environ["DISABLE_LLM_SYNTHESIS"] = "true"
    
    def tearDown(self):
        """Clean up environment"""
        if "DISABLE_LLM_SYNTHESIS" in os.environ:
            del os.environ["DISABLE_LLM_SYNTHESIS"]
    
    def test_synthesize_with_empty_context(self):
        """Test synthesis with no context chunks"""
        result = synthesize_answer("What is machine learning?", [])
        
        self.assertIn("don't have any indexed documents", result)
        self.assertIn("REBUILD", result)
    
    def test_synthesize_with_single_chunk(self):
        """Test synthesis with single context chunk"""
        chunks = [
            {
                "text": "Machine learning is a subset of AI that enables systems to learn from data.",
                "source": "ml_basics.md"
            }
        ]
        
        result = synthesize_answer("What is machine learning?", chunks)
        
        self.assertIn("Machine learning", result)
        self.assertIn("ml_basics.md", result)
    
    def test_synthesize_with_multiple_chunks(self):
        """Test synthesis with multiple context chunks"""
        chunks = [
            {
                "text": "Machine learning uses algorithms to learn patterns.",
                "source": "ml_intro.md"
            },
            {
                "text": "Deep learning is a type of machine learning.",
                "source": "dl_basics.md"
            }
        ]
        
        result = synthesize_answer("What is ML?", chunks)
        
        # Should include content from both sources
        self.assertIn("ml_intro.md", result)
        self.assertIn("dl_basics.md", result)
    
    def test_synthesize_removes_duplicates(self):
        """Test that synthesis removes duplicate chunks"""
        chunks = [
            {
                "text": "Same content about ML",
                "source": "source1.md"
            },
            {
                "text": "Same content about ML",
                "source": "source2.md"
            }
        ]
        
        result = synthesize_answer("What is ML?", chunks)
        
        # Should only include one source (deduplication)
        # Count occurrences of "From"
        from_count = result.count("**From")
        self.assertEqual(from_count, 1)
    
    def test_synthesize_groups_by_source(self):
        """Test that chunks are grouped by source"""
        chunks = [
            {
                "text": "ML part 1",
                "source": "ml.md"
            },
            {
                "text": "DL content",
                "source": "dl.md"
            },
            {
                "text": "ML part 2",
                "source": "ml.md"
            }
        ]
        
        result = synthesize_answer("What is ML?", chunks)
        
        # Should have 2 distinct sources
        self.assertIn("ml.md", result)
        self.assertIn("dl.md", result)
    
    def test_synthesize_includes_query(self):
        """Test that synthesis includes the original query"""
        query = "What is deep learning?"
        chunks = [
            {
                "text": "Deep learning uses neural networks",
                "source": "dl.md"
            }
        ]
        
        result = synthesize_answer(query, chunks)
        
        self.assertIn(query, result)
    
    def test_synthesize_includes_summary(self):
        """Test that synthesis includes a summary section"""
        chunks = [
            {
                "text": "Content 1",
                "source": "doc1.md"
            },
            {
                "text": "Content 2",
                "source": "doc2.md"
            }
        ]
        
        result = synthesize_answer("Test query", chunks)
        
        self.assertIn("Summary:", result)
        self.assertIn("2 source(s)", result)
    
    def test_synthesize_truncates_long_content(self):
        """Test that long content is truncated"""
        long_text = "A" * 500  # Very long text
        chunks = [
            {
                "text": long_text,
                "source": "long.md"
            }
        ]
        
        result = synthesize_answer("Query", chunks)
        
        # Should include ellipsis for truncation
        self.assertIn("...", result)
    
    def test_synthesize_with_special_characters(self):
        """Test synthesis with special characters in content"""
        chunks = [
            {
                "text": "Code example: `x = y + z` and **bold text**",
                "source": "code.md"
            }
        ]
        
        result = synthesize_answer("Show code", chunks)
        
        # Should preserve special characters
        self.assertIn("`", result)
        self.assertIn("**", result)


if __name__ == '__main__':
    unittest.main()
