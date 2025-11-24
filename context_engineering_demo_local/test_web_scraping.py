"""
Test Web Scraping with Free APIs
Tests all available scraping methods
"""

import sys

def test_scraping_availability():
    """Check which scraping methods are available"""
    print("\n" + "="*60)
    print("  WEB SCRAPING AVAILABILITY TEST")
    print("="*60 + "\n")
    
    from ingestors.web_scraper import get_available_methods
    
    methods = get_available_methods()
    
    print("Available Methods:")
    for method, available in methods.items():
        status = "✅ Ready" if available else "❌ Not configured"
        print(f"  {method:15} {status}")
    
    return methods


def test_jina_scraping():
    """Test Jina AI Reader (no API key needed)"""
    print("\n" + "="*60)
    print("  JINA AI READER TEST")
    print("="*60 + "\n")
    
    try:
        from ingestors.jina_web import crawl
        
        test_url = "https://en.wikipedia.org/wiki/Machine_learning"
        print(f"Testing URL: {test_url}\n")
        
        result = crawl([test_url])
        
        if result:
            print(f"\n✅ Successfully scraped {len(result)} chunks")
            print(f"\nFirst chunk preview:")
            print("-" * 60)
            print(result[0]['text'][:300] + "...")
            print("-" * 60)
            return True
        else:
            print("❌ No content scraped")
            return False
            
    except Exception as e:
        print(f"❌ Jina scraping failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_beautifulsoup_scraping():
    """Test BeautifulSoup scraping"""
    print("\n" + "="*60)
    print("  BEAUTIFULSOUP TEST")
    print("="*60 + "\n")
    
    try:
        from ingestors.beautifulsoup_web import crawl
        
        test_url = "https://en.wikipedia.org/wiki/Artificial_intelligence"
        print(f"Testing URL: {test_url}\n")
        
        result = crawl([test_url])
        
        if result:
            print(f"\n✅ Successfully scraped {len(result)} chunks")
            print(f"\nFirst chunk preview:")
            print("-" * 60)
            print(result[0]['text'][:300] + "...")
            print("-" * 60)
            return True
        else:
            print("❌ No content scraped")
            return False
            
    except ImportError as e:
        print(f"⚠️ BeautifulSoup not installed: {e}")
        print("   Install with: pip install beautifulsoup4 html2text lxml")
        return False
    except Exception as e:
        print(f"❌ BeautifulSoup scraping failed: {e}")
        return False


def test_unified_scraper():
    """Test the unified web scraper with auto mode"""
    print("\n" + "="*60)
    print("  UNIFIED SCRAPER TEST (AUTO MODE)")
    print("="*60 + "\n")
    
    try:
        from ingestors.web_scraper import crawl
        
        test_url = "https://python.org"
        print(f"Testing URL: {test_url}")
        print("Mode: auto (tries all available methods)\n")
        
        result = crawl([test_url], method="auto")
        
        if result:
            print(f"\n✅ Successfully scraped {len(result)} chunks")
            print(f"\nFirst chunk preview:")
            print("-" * 60)
            print(result[0]['text'][:300] + "...")
            print("-" * 60)
            return True
        else:
            print("❌ No content scraped")
            return False
            
    except Exception as e:
        print(f"❌ Unified scraper failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all scraping tests"""
    print("\n🧪 Testing Web Scraping Integration\n")
    
    try:
        # Test 1: Check availability
        methods = test_scraping_availability()
        
        # Test 2: Jina AI (recommended - no API key)
        jina_works = test_jina_scraping()
        
        # Test 3: BeautifulSoup (fallback)
        bs_works = test_beautifulsoup_scraping()
        
        # Test 4: Unified scraper
        unified_works = test_unified_scraper()
        
        # Summary
        print("\n" + "="*60)
        print("  TEST SUMMARY")
        print("="*60)
        print(f"  Jina AI:        {'✅' if jina_works else '❌'}")
        print(f"  BeautifulSoup:  {'✅' if bs_works else '❌'}")
        print(f"  Unified Auto:   {'✅' if unified_works else '❌'}")
        print("="*60 + "\n")
        
        if jina_works or bs_works:
            print("✅ Web scraping is working!")
            print("\nRecommendation:")
            if jina_works:
                print("  Use Jina AI Reader (best quality, no setup)")
            elif bs_works:
                print("  Use BeautifulSoup (works for most sites)")
        else:
            print("⚠️ No scraping methods working")
            print("\nTo fix:")
            print("  1. Install dependencies: pip install beautifulsoup4 html2text lxml")
            print("  2. Check internet connection")
            print("  3. Try different URLs")
        
        print("\n✅ All tests completed!\n")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
