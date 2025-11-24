"""Unit tests for memory/zep_store.py"""
import unittest
import os
import sys
import json
import tempfile

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from memory import zep_store


class TestMemory(unittest.TestCase):
    """Test memory storage functionality"""
    
    def setUp(self):
        """Create temporary memory file"""
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.jsonl')
        self.temp_file.close()
        self.original_file = "memory.jsonl"
        
        # Temporarily replace memory.jsonl with test file
        if os.path.exists(self.original_file):
            os.rename(self.original_file, self.original_file + ".bak")
        
        # Point to temp file
        import memory.zep_store
        self.old_append = memory.zep_store._fallback_append
        
        def temp_append(user, message, response):
            with open(self.temp_file.name, "a", encoding="utf-8") as f:
                f.write(json.dumps({"user": user, "message": message, "response": response}) + "\n")
        
        memory.zep_store._fallback_append = temp_append
    
    def tearDown(self):
        """Clean up temporary file"""
        import memory.zep_store
        memory.zep_store._fallback_append = self.old_append
        
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)
        
        # Restore original
        if os.path.exists(self.original_file + ".bak"):
            if os.path.exists(self.original_file):
                os.remove(self.original_file)
            os.rename(self.original_file + ".bak", self.original_file)
    
    def test_append_creates_entry(self):
        """Test that append creates a memory entry"""
        zep_store.append("testuser", "What is ML?", "Machine learning is...")
        
        # Read the file
        with open(self.temp_file.name, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        self.assertEqual(len(lines), 1)
        
        entry = json.loads(lines[0])
        self.assertEqual(entry["user"], "testuser")
        self.assertEqual(entry["message"], "What is ML?")
        self.assertIn("Machine learning", entry["response"])
    
    def test_append_multiple_entries(self):
        """Test appending multiple entries"""
        zep_store.append("user1", "Question 1", "Answer 1")
        zep_store.append("user1", "Question 2", "Answer 2")
        zep_store.append("user2", "Question 3", "Answer 3")
        
        with open(self.temp_file.name, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        self.assertEqual(len(lines), 3)
    
    def test_recent_returns_user_history(self):
        """Test that recent returns history for specific user"""
        # Create memory file with test data
        with open("memory.jsonl", "w", encoding="utf-8") as f:
            f.write(json.dumps({"user": "alice", "message": "Q1", "response": "A1"}) + "\n")
            f.write(json.dumps({"user": "bob", "message": "Q2", "response": "A2"}) + "\n")
            f.write(json.dumps({"user": "alice", "message": "Q3", "response": "A3"}) + "\n")
        
        alice_history = zep_store.recent("alice", k=10)
        
        self.assertEqual(len(alice_history), 2)
        self.assertEqual(alice_history[0]["message"], "Q1")
        self.assertEqual(alice_history[1]["message"], "Q3")
    
    def test_recent_respects_k_limit(self):
        """Test that recent respects the k parameter"""
        with open("memory.jsonl", "w", encoding="utf-8") as f:
            for i in range(10):
                f.write(json.dumps({"user": "alice", "message": f"Q{i}", "response": f"A{i}"}) + "\n")
        
        history = zep_store.recent("alice", k=3)
        
        self.assertEqual(len(history), 3)
        # Should return last 3
        self.assertEqual(history[0]["message"], "Q7")
        self.assertEqual(history[1]["message"], "Q8")
        self.assertEqual(history[2]["message"], "Q9")
    
    def test_recent_empty_file(self):
        """Test recent with empty memory file"""
        # Ensure file doesn't exist
        if os.path.exists("memory.jsonl"):
            os.remove("memory.jsonl")
        
        history = zep_store.recent("alice", k=5)
        
        self.assertEqual(history, [])
    
    def test_recent_no_matching_user(self):
        """Test recent when user has no history"""
        with open("memory.jsonl", "w", encoding="utf-8") as f:
            f.write(json.dumps({"user": "alice", "message": "Q1", "response": "A1"}) + "\n")
        
        history = zep_store.recent("bob", k=5)
        
        self.assertEqual(history, [])
    
    def test_append_with_special_characters(self):
        """Test appending entries with special characters"""
        zep_store.append("user", "What's ML?", "It's a type of AI")
        
        with open(self.temp_file.name, "r", encoding="utf-8") as f:
            entry = json.loads(f.readline())
        
        self.assertEqual(entry["message"], "What's ML?")
        self.assertEqual(entry["response"], "It's a type of AI")
    
    def test_append_with_unicode(self):
        """Test appending entries with unicode characters"""
        zep_store.append("user", "こんにちは", "Hello in Japanese: こんにちは")
        
        with open(self.temp_file.name, "r", encoding="utf-8") as f:
            entry = json.loads(f.readline())
        
        self.assertIn("こんにちは", entry["message"])
        self.assertIn("こんにちは", entry["response"])


if __name__ == '__main__':
    unittest.main()
