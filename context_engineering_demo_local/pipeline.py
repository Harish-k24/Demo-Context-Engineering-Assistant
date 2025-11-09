# pipeline.py
from orchestrate import run_query, build_index
from dotenv import load_dotenv
import json
import sys

load_dotenv()

def run(q, user='harish'):
    """
    Legacy wrapper for backwards compatibility.
    Executes the context engineering workflow.
    """
    result = run_query(q, user)
    return {
        'answer': result['answer'],
        'context': result['sources'],
        'history': result['recent']
    }

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--index':
        # Build index: python pipeline.py --index
        build_index()
        print("Index built successfully")
    else:
        # Run query: python pipeline.py "your question"
        query = ' '.join(sys.argv[1:]) or 'context engineering for RAG'
        result = run(query)
        print(json.dumps(result, indent=2))
