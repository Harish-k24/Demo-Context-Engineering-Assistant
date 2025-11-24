"""
Test runner for all unit tests in the Context Engineering Assistant

Usage:
    python run_all_tests.py              # Run all tests
    python run_all_tests.py -v           # Run with verbose output
    python run_all_tests.py TestEmbed    # Run specific test class
"""

import sys
import unittest
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Discover and run all tests
if __name__ == '__main__':
    # Set environment for testing
    os.environ["DISABLE_LLM_SYNTHESIS"] = "true"
    os.environ["ENABLE_WEB_FALLBACK"] = "false"
    
    # Discover all tests in the tests directory
    loader = unittest.TestLoader()
    
    # Check if specific test is requested
    if len(sys.argv) > 1 and not sys.argv[1].startswith('-'):
        # Run specific test
        test_name = sys.argv[1]
        suite = loader.loadTestsFromName(f'tests.{test_name}')
    else:
        # Run all tests
        suite = loader.discover('tests', pattern='test_*.py')
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2 if '-v' in sys.argv else 1)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 70)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Skipped: {len(result.skipped)}")
    print("=" * 70)
    
    # Exit with error code if tests failed
    sys.exit(not result.wasSuccessful())
