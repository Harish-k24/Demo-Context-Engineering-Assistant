"""
🔑 API Keys Configuration Test
Tests all environment variables and API key configurations
"""
import os
from pathlib import Path

# Try to load .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
    dotenv_loaded = True
except ImportError:
    dotenv_loaded = False
    print("⚠️  python-dotenv not installed. Install with: pip install python-dotenv")


def test_required_config():
    """Test required configuration"""
    print("\n" + "="*60)
    print("✅ REQUIRED CONFIGURATION")
    print("="*60)
    
    required = {
        'MILVUS_HOST': '127.0.0.1',
        'MILVUS_PORT': '19530',
        'MILVUS_COLLECTION': 'ce_chunks',
        'EMBED_MODEL': 'sentence-transformers/all-MiniLM-L6-v2'
    }
    
    all_good = True
    for key, default in required.items():
        value = os.getenv(key, default)
        status = "✅" if value else "❌"
        print(f"{status} {key:20s} = {value}")
        if not value:
            all_good = False
    
    return all_good


def test_optional_apis():
    """Test optional API keys"""
    print("\n" + "="*60)
    print("⚠️  OPTIONAL API KEYS")
    print("="*60)
    
    apis = {
        'OPENAI_API_KEY': {
            'purpose': 'AI agent synthesis',
            'fallback': 'Text-based synthesis',
            'url': 'https://platform.openai.com/api-keys'
        },
        'FIRECRAWL_API_KEY': {
            'purpose': 'Web scraping',
            'fallback': 'Web scraping disabled',
            'url': 'https://www.firecrawl.dev/app/api-keys'
        },
        'ZEP_API_KEY': {
            'purpose': 'Enhanced memory',
            'fallback': 'JSONL file memory',
            'url': 'https://www.getzep.com'
        }
    }
    
    configured = 0
    for key, info in apis.items():
        value = os.getenv(key)
        if value:
            # Mask the key for security
            masked = value[:8] + "..." + value[-4:] if len(value) > 12 else "***"
            print(f"✅ {key:20s} = {masked}")
            print(f"   └─ Purpose: {info['purpose']}")
            configured += 1
        else:
            print(f"❌ {key:20s} = Not configured")
            print(f"   ├─ Purpose: {info['purpose']}")
            print(f"   ├─ Fallback: {info['fallback']}")
            print(f"   └─ Get key: {info['url']}")
    
    return configured


def test_free_apis():
    """Test free APIs (no key required)"""
    print("\n" + "="*60)
    print("🆓 FREE APIs (No Key Required)")
    print("="*60)
    
    arxiv_max = os.getenv('ARXIV_MAX_RESULTS', '5')
    print(f"✅ arXiv API")
    print(f"   ├─ Status: Always available (no key needed)")
    print(f"   ├─ Max results: {arxiv_max}")
    print(f"   └─ Purpose: Academic paper search")


def test_application_config():
    """Test application configuration"""
    print("\n" + "="*60)
    print("🚀 APPLICATION CONFIGURATION")
    print("="*60)
    
    config = {
        'API_HOST': os.getenv('API_HOST', 'localhost'),
        'API_PORT': os.getenv('API_PORT', '8000'),
        'STREAMLIT_PORT': os.getenv('STREAMLIT_PORT', '8501'),
        'LOG_LEVEL': os.getenv('LOG_LEVEL', 'INFO'),
        'DEFAULT_TOP_K': os.getenv('DEFAULT_TOP_K', '6'),
        'MAX_TOP_K': os.getenv('MAX_TOP_K', '12'),
        'QUERY_TIMEOUT': os.getenv('QUERY_TIMEOUT', '30')
    }
    
    for key, value in config.items():
        print(f"  {key:20s} = {value}")


def test_file_structure():
    """Test file structure"""
    print("\n" + "="*60)
    print("📁 FILE STRUCTURE")
    print("="*60)
    
    files = {
        '.env': 'Environment variables file',
        '.env.example': 'Template for .env file',
        'docker-compose.yml': 'Milvus setup',
        'requirements.txt': 'Python dependencies',
        'app_ui.py': 'Streamlit UI'
    }
    
    for file, desc in files.items():
        exists = Path(file).exists()
        status = "✅" if exists else "❌"
        print(f"{status} {file:25s} - {desc}")


def test_docker_milvus():
    """Test if Docker and Milvus are accessible"""
    print("\n" + "="*60)
    print("🐳 DOCKER & MILVUS STATUS")
    print("="*60)
    
    # Check if docker-compose.yml exists
    if not Path('docker-compose.yml').exists():
        print("❌ docker-compose.yml not found")
        return
    
    # Try to import pymilvus
    try:
        from pymilvus import connections
        print("✅ pymilvus installed")
        
        # Try to connect
        try:
            host = os.getenv('MILVUS_HOST', '127.0.0.1')
            port = os.getenv('MILVUS_PORT', '19530')
            connections.connect("test", host=host, port=port)
            print(f"✅ Connected to Milvus at {host}:{port}")
            connections.disconnect("test")
        except Exception as e:
            print(f"❌ Cannot connect to Milvus: {e}")
            print(f"   └─ Make sure to run: docker-compose up -d")
    except ImportError:
        print("❌ pymilvus not installed")
        print("   └─ Install with: pip install pymilvus")


def print_summary(required_ok, optional_count):
    """Print summary"""
    print("\n" + "="*60)
    print("📊 SUMMARY")
    print("="*60)
    
    if required_ok:
        print("✅ Required configuration: COMPLETE")
    else:
        print("❌ Required configuration: INCOMPLETE")
        print("   └─ Fix missing required variables in .env")
    
    print(f"⚠️  Optional API keys: {optional_count}/3 configured")
    
    if optional_count == 0:
        print("\n💡 SYSTEM STATUS: Fully functional with basic features")
        print("   - Local document search: ✅")
        print("   - arXiv paper search: ✅")
        print("   - Text synthesis: ✅")
        print("   - JSONL memory: ✅")
        print("\n   Configure optional APIs for enhanced features:")
        print("   - OpenAI: Better AI-powered answers")
        print("   - Firecrawl: Web page scraping")
        print("   - Zep: Advanced memory system")
    elif optional_count < 3:
        print(f"\n💡 SYSTEM STATUS: {optional_count} optional feature(s) enabled")
        print("   Configure remaining APIs for full functionality")
    else:
        print("\n💡 SYSTEM STATUS: All features enabled! 🎉")
    
    print("\n" + "="*60)
    print("📚 NEXT STEPS")
    print("="*60)
    if not required_ok:
        print("1. Fix required configuration in .env")
        print("2. See docs/API_KEYS_GUIDE.md for help")
    else:
        print("1. Start Milvus: docker-compose up -d")
        print("2. Start FastAPI: uvicorn app.app:app --reload")
        print("3. Start UI: py -m streamlit run app_ui.py")
        print("4. Visit: http://localhost:8501")
    print("\n📖 Documentation: docs/API_KEYS_GUIDE.md")


def main():
    """Main test function"""
    print("\n" + "="*60)
    print("🔑 CONTEXT ENGINEERING ASSISTANT - API CONFIGURATION TEST")
    print("="*60)
    print(f"Version: 1.0.0")
    print(f"Date: November 9, 2025")
    
    if dotenv_loaded:
        print("✅ .env file loaded")
    else:
        print("⚠️  .env file not loaded (python-dotenv missing)")
    
    # Run tests
    required_ok = test_required_config()
    optional_count = test_optional_apis()
    test_free_apis()
    test_application_config()
    test_file_structure()
    test_docker_milvus()
    
    # Print summary
    print_summary(required_ok, optional_count)


if __name__ == "__main__":
    main()
