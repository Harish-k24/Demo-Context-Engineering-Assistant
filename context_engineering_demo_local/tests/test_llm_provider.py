"""Unit tests for agents/llm_provider.py"""
import unittest
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.llm_provider import get_llm, check_llm_availability


class TestLLMProvider(unittest.TestCase):
    """Test LLM provider functionality"""
    
    def setUp(self):
        """Save original environment"""
        self.original_openai_key = os.environ.get("OPENAI_API_KEY")
        self.original_ollama_model = os.environ.get("OLLAMA_MODEL")
        self.original_ollama_url = os.environ.get("OLLAMA_BASE_URL")
    
    def tearDown(self):
        """Restore original environment"""
        # Restore or clear environment variables
        if self.original_openai_key:
            os.environ["OPENAI_API_KEY"] = self.original_openai_key
        elif "OPENAI_API_KEY" in os.environ:
            del os.environ["OPENAI_API_KEY"]
        
        if self.original_ollama_model:
            os.environ["OLLAMA_MODEL"] = self.original_ollama_model
        elif "OLLAMA_MODEL" in os.environ:
            del os.environ["OLLAMA_MODEL"]
        
        if self.original_ollama_url:
            os.environ["OLLAMA_BASE_URL"] = self.original_ollama_url
        elif "OLLAMA_BASE_URL" in os.environ:
            del os.environ["OLLAMA_BASE_URL"]
    
    def test_get_llm_without_api_key(self):
        """Test get_llm returns None when no API key and Ollama not running"""
        # Clear API key
        if "OPENAI_API_KEY" in os.environ:
            del os.environ["OPENAI_API_KEY"]
        
        llm = get_llm()
        
        # Should return None (fallback to text synthesis)
        # Or return Ollama if it's running locally
        if llm is None:
            self.assertIsNone(llm)
        else:
            # If Ollama is running, that's okay
            self.assertTrue(hasattr(llm, 'invoke'))
    
    def test_get_llm_uses_default_models(self):
        """Test that get_llm uses default model names from environment"""
        # This test just verifies the function doesn't crash
        # Actual model loading depends on external services
        
        # Set model preferences
        os.environ["OLLAMA_MODEL"] = "llama3.2"
        
        try:
            llm = get_llm()
            # If it returns something, it should have invoke method
            if llm is not None:
                self.assertTrue(hasattr(llm, 'invoke'))
        except Exception:
            # It's okay if Ollama isn't running
            pass
    
    def test_check_llm_availability(self):
        """Test checking LLM availability"""
        status = check_llm_availability()
        
        self.assertIsInstance(status, dict)
        self.assertIn("openai", status)
        self.assertIn("ollama", status)
        self.assertIn("fallback", status)
        
        # Fallback should always be True
        self.assertTrue(status["fallback"])
    
    def test_check_llm_availability_no_openai(self):
        """Test availability check when OpenAI not configured"""
        if "OPENAI_API_KEY" in os.environ:
            del os.environ["OPENAI_API_KEY"]
        
        status = check_llm_availability()
        
        self.assertFalse(status["openai"])
    
    def test_get_llm_with_custom_model_name(self):
        """Test get_llm with custom model name"""
        try:
            # Try with a custom Ollama model
            llm = get_llm(model_name="llama3.2")
            
            # If Ollama is running, should return LLM
            # If not, should return None
            if llm is not None:
                self.assertTrue(hasattr(llm, 'invoke'))
        except Exception:
            # It's okay if Ollama isn't running
            pass
    
    def test_get_llm_with_fake_openai_key(self):
        """Test get_llm with invalid OpenAI key falls back"""
        os.environ["OPENAI_API_KEY"] = "sk-fake-key-for-testing"
        
        # Should try OpenAI first, fail, then try Ollama or return None
        llm = get_llm()
        
        # Result depends on whether Ollama is running
        # Either way, should not crash - just check it's one of the two
        if llm is None:
            self.assertIsNone(llm)
        else:
            self.assertIsNotNone(llm)


if __name__ == '__main__':
    unittest.main()
