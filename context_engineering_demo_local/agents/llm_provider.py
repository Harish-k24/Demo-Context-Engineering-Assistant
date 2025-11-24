# agents/llm_provider.py
"""
LLM Provider with fallback support:
1. OpenAI (if API key available)
2. Ollama (local fallback)
3. Simple text synthesis (no LLM)
"""

import os
from typing import Optional

def get_llm(model_name: Optional[str] = None):
    """
    Get LLM with automatic fallback:
    1. Try OpenAI if OPENAI_API_KEY is set
    2. Fall back to Ollama (local)
    3. Return None if neither available (triggers text-based fallback)
    
    Args:
        model_name: Optional model name override
                   - For OpenAI: "gpt-4", "gpt-3.5-turbo", etc.
                   - For Ollama: "llama3.2", "mistral", "phi3", etc.
    
    Returns:
        LLM instance or None
    """
    openai_key = os.getenv("OPENAI_API_KEY", "").strip()
    
    # Try OpenAI first if API key is available
    if openai_key and openai_key != "":
        try:
            from langchain_openai import ChatOpenAI
            
            if not model_name:
                model_name = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
            
            llm = ChatOpenAI(
                model=model_name,
                temperature=0.7,
                openai_api_key=openai_key
            )
            print(f"✅ Using OpenAI: {model_name}")
            return llm
        except ImportError:
            print("⚠️ langchain-openai not installed. Install with: pip install langchain-openai")
        except Exception as e:
            print(f"⚠️ OpenAI initialization failed: {e}")
    
    # Try Ollama as fallback
    try:
        from langchain_ollama import ChatOllama
        
        if not model_name:
            model_name = os.getenv("OLLAMA_MODEL", "llama3.2")
        
        base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        
        llm = ChatOllama(
            model=model_name,
            temperature=0.7,
            base_url=base_url,
            timeout=10.0,  # 10s timeout to prevent slow responses
            request_timeout=10.0
        )
        
        # Test if Ollama is actually running
        try:
            # Quick test to see if we can connect
            import httpx
            response = httpx.get(f"{base_url}/api/tags", timeout=2.0)
            if response.status_code == 200:
                print(f"✅ Using Ollama (local): {model_name}")
                print(f"   Endpoint: {base_url}")
                return llm
            else:
                print("⚠️ Ollama service not responding properly")
        except Exception as conn_error:
            print(f"⚠️ Ollama not running on {base_url}")
            print(f"   Start Ollama with: ollama serve")
            print(f"   Then pull a model: ollama pull {model_name}")
            print(f"   Or run setup script: .\\setup_ollama.ps1")
    
    except ImportError:
        print("⚠️ langchain-ollama not installed. Install with: pip install langchain-ollama")
    except Exception as e:
        print(f"⚠️ Ollama initialization failed: {e}")
    
    # No LLM available - return None to trigger text-based fallback
    print("ℹ️ No LLM available - using text-based synthesis fallback")
    return None


def check_llm_availability():
    """
    Check which LLM providers are available
    
    Returns:
        dict with availability status
    """
    status = {
        "openai": False,
        "ollama": False,
        "fallback": True
    }
    
    # Check OpenAI
    openai_key = os.getenv("OPENAI_API_KEY", "").strip()
    if openai_key and openai_key != "":
        try:
            from langchain_openai import ChatOpenAI
            status["openai"] = True
        except ImportError:
            pass
    
    # Check Ollama
    try:
        import httpx
        response = httpx.get("http://localhost:11434/api/tags", timeout=2.0)
        if response.status_code == 200:
            status["ollama"] = True
    except:
        pass
    
    return status
