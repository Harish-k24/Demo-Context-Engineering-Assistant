"""
Test LLM Provider Integration
Tests OpenAI, Ollama, and text fallback modes
"""

import os
import sys

def test_llm_availability():
    """Test which LLM providers are available"""
    print("\n" + "="*60)
    print("  LLM PROVIDER AVAILABILITY TEST")
    print("="*60 + "\n")
    
    from agents.llm_provider import check_llm_availability
    
    status = check_llm_availability()
    
    print("Provider Status:")
    print(f"  OpenAI:   {'✅ Available' if status['openai'] else '❌ Not configured'}")
    print(f"  Ollama:   {'✅ Running' if status['ollama'] else '❌ Not running'}")
    print(f"  Fallback: {'✅ Available' if status['fallback'] else '❌ Error'}")
    
    return status


def test_get_llm():
    """Test getting LLM instance"""
    print("\n" + "="*60)
    print("  LLM INSTANCE TEST")
    print("="*60 + "\n")
    
    from agents.llm_provider import get_llm
    
    llm = get_llm()
    
    if llm:
        print("✅ LLM initialized successfully")
        print(f"   Type: {type(llm).__name__}")
        return True
    else:
        print("ℹ️  No LLM available - will use text fallback")
        return False


def test_synthesis():
    """Test answer synthesis with current LLM"""
    print("\n" + "="*60)
    print("  SYNTHESIS TEST")
    print("="*60 + "\n")
    
    from agents.synth_agent import synthesize_answer
    
    # Mock context
    test_context = [
        {
            "text": "Machine learning is a subset of artificial intelligence that enables computers to learn from data without being explicitly programmed.",
            "source": "test_doc.md",
            "score": 0.95
        },
        {
            "text": "There are three main types of machine learning: supervised learning, unsupervised learning, and reinforcement learning.",
            "source": "test_doc_2.md",
            "score": 0.92
        }
    ]
    
    query = "What is machine learning?"
    
    print(f"Query: {query}")
    print(f"Context: {len(test_context)} chunks\n")
    print("Generating answer...\n")
    
    answer = synthesize_answer(query, test_context)
    
    print("="*60)
    print("ANSWER:")
    print("="*60)
    print(answer)
    print("="*60 + "\n")
    
    return answer


def test_empty_context():
    """Test synthesis with no context (should return helpful message)"""
    print("\n" + "="*60)
    print("  EMPTY CONTEXT TEST")
    print("="*60 + "\n")
    
    from agents.synth_agent import synthesize_answer
    
    query = "What is quantum computing?"
    
    print(f"Query: {query}")
    print("Context: 0 chunks (empty)\n")
    print("Generating answer...\n")
    
    answer = synthesize_answer(query, [])
    
    print("="*60)
    print("ANSWER:")
    print("="*60)
    print(answer)
    print("="*60 + "\n")
    
    return answer


def main():
    """Run all tests"""
    print("\n🧪 Testing LLM Integration\n")
    
    try:
        # Test 1: Check availability
        status = test_llm_availability()
        
        # Test 2: Get LLM instance
        has_llm = test_get_llm()
        
        # Test 3: Synthesis with context
        test_synthesis()
        
        # Test 4: Synthesis without context
        test_empty_context()
        
        # Summary
        print("\n" + "="*60)
        print("  TEST SUMMARY")
        print("="*60)
        print(f"  OpenAI:     {'✅' if status['openai'] else '❌'}")
        print(f"  Ollama:     {'✅' if status['ollama'] else '❌'}")
        print(f"  Fallback:   ✅")
        print(f"  Active LLM: {'✅ Yes' if has_llm else '📝 Text mode'}")
        print("="*60 + "\n")
        
        if has_llm:
            if status['openai']:
                print("✅ Using OpenAI for synthesis")
            elif status['ollama']:
                print("✅ Using Ollama for synthesis")
        else:
            print("ℹ️  Using text-based synthesis (no LLM)")
            print("   To enable AI synthesis:")
            print("   - OpenAI: Set OPENAI_API_KEY in .env")
            print("   - Ollama:  Run .\\setup_ollama.ps1")
        
        print("\n✅ All tests completed!\n")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
