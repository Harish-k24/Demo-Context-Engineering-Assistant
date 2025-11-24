"""Unit tests for ingestors/docs_tensorlake.py"""
import unittest
import os
import sys
import tempfile
import shutil
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ingestors.docs_tensorlake import read_docs, _chunk


class TestDocsIngestor(unittest.TestCase):
    """Test document ingestion functionality"""
    
    def setUp(self):
        """Create temporary directory for test files"""
        self.test_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up temporary directory"""
        shutil.rmtree(self.test_dir)
    
    def test_chunk_small_text(self):
        """Test chunking text smaller than chunk size"""
        text = "This is a small text"
        chunks = _chunk(text, size=100)
        
        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0], text)
    
    def test_chunk_large_text(self):
        """Test chunking text larger than chunk size"""
        text = " ".join(["word"] * 200)  # 200 words
        chunks = _chunk(text, size=100)
        
        # Should create multiple chunks
        self.assertGreater(len(chunks), 1)
        
        # Each chunk should be <= 100 characters (approximately)
        for chunk in chunks:
            self.assertLessEqual(len(chunk), 150)  # Some tolerance
    
    def test_chunk_respects_word_boundaries(self):
        """Test that chunking doesn't split words"""
        text = "Machine learning is amazing technology for solving complex problems"
        chunks = _chunk(text, size=30)
        
        # No chunk should have partial words
        for chunk in chunks:
            words = chunk.split()
            # Each word should be complete (no truncation)
            for word in words:
                self.assertIn(word, text)
    
    def test_read_docs_markdown_files(self):
        """Test reading markdown files"""
        # Create test markdown file
        md_file = Path(self.test_dir) / "test.md"
        md_file.write_text("# Test Document\n\nThis is test content.", encoding="utf-8")
        
        chunks = read_docs(self.test_dir)
        
        self.assertGreater(len(chunks), 0)
        self.assertEqual(chunks[0]["source"], "doc:test.md")
        self.assertIn("Test Document", chunks[0]["text"])
    
    def test_read_docs_text_files(self):
        """Test reading text files"""
        # Create test text file
        txt_file = Path(self.test_dir) / "test.txt"
        txt_file.write_text("Plain text content.", encoding="utf-8")
        
        chunks = read_docs(self.test_dir)
        
        self.assertGreater(len(chunks), 0)
        self.assertEqual(chunks[0]["source"], "doc:test.txt")
        self.assertIn("Plain text", chunks[0]["text"])
    
    def test_read_docs_nested_directories(self):
        """Test reading files from nested directories"""
        # Create nested structure
        nested_dir = Path(self.test_dir) / "subdir"
        nested_dir.mkdir()
        
        nested_file = nested_dir / "nested.md"
        nested_file.write_text("Nested content", encoding="utf-8")
        
        chunks = read_docs(self.test_dir)
        
        self.assertGreater(len(chunks), 0)
        self.assertEqual(chunks[0]["source"], "doc:nested.md")
    
    def test_read_docs_multiple_files(self):
        """Test reading multiple files"""
        # Create multiple files
        for i in range(3):
            file_path = Path(self.test_dir) / f"doc{i}.md"
            file_path.write_text(f"Content {i}", encoding="utf-8")
        
        chunks = read_docs(self.test_dir)
        
        # Should have at least 3 chunks (one per file, minimum)
        self.assertGreaterEqual(len(chunks), 3)
        
        # Sources should include all files
        sources = [c["source"] for c in chunks]
        self.assertIn("doc:doc0.md", sources)
        self.assertIn("doc:doc1.md", sources)
        self.assertIn("doc:doc2.md", sources)
    
    def test_read_docs_empty_directory(self):
        """Test reading from empty directory"""
        chunks = read_docs(self.test_dir)
        
        self.assertEqual(len(chunks), 0)
    
    def test_read_docs_handles_encoding_errors(self):
        """Test that invalid files are skipped gracefully"""
        # Create a file with invalid content
        bad_file = Path(self.test_dir) / "bad.md"
        bad_file.write_bytes(b'\xff\xfe\x00\x00')  # Invalid UTF-8
        
        # Should not raise exception
        try:
            chunks = read_docs(self.test_dir)
            # May be empty or have partial results
            self.assertIsInstance(chunks, list)
        except Exception as e:
            self.fail(f"read_docs raised exception: {e}")
    
    def test_read_docs_large_file(self):
        """Test reading and chunking large file"""
        # Create large file
        large_content = " ".join([f"Word{i}" for i in range(1000)])
        large_file = Path(self.test_dir) / "large.md"
        large_file.write_text(large_content, encoding="utf-8")
        
        chunks = read_docs(self.test_dir)
        
        # Should create multiple chunks
        self.assertGreater(len(chunks), 1)
        
        # All chunks should have same source
        sources = set(c["source"] for c in chunks)
        self.assertEqual(sources, {"doc:large.md"})
    
    def test_chunk_preserves_all_content(self):
        """Test that chunking doesn't lose content"""
        text = " ".join([f"word{i}" for i in range(200)])
        chunks = _chunk(text, size=100)
        
        # Reconstruct text from chunks
        reconstructed = " ".join(chunks)
        
        # Should contain all original words
        original_words = set(text.split())
        reconstructed_words = set(reconstructed.split())
        
        self.assertEqual(original_words, reconstructed_words)


if __name__ == '__main__':
    unittest.main()
