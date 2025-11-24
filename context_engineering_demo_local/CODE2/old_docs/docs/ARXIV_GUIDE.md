# 📚 How to Load New Data from arXiv

## 🎯 Important Concept

**arXiv papers are fetched DURING INDEX BUILD, not during queries!**

This means you need to **rebuild the index** to get new arXiv papers. The system:
1. Searches arXiv for papers matching your query
2. Extracts paper titles
3. Embeds them into 384-dim vectors
4. Stores them in Milvus vector database
5. Makes them searchable across all your queries

---

## 📋 Method 1: Using the UI (Easiest) ✅

### Steps:

1. **Open the UI:**
   ```
   http://localhost:8501
   ```

2. **In the SIDEBAR, find the arXiv Search Query input:**
   ```
   ┌─────────────────────────────────────┐
   │ 📚 arXiv Search Query               │
   │ [machine learning]                  │
   │                                     │
   │      [🔄 Rebuild Index]             │
   └─────────────────────────────────────┘
   ```

3. **Enter your desired topic:**

   **Popular Topics to Try:**
   - `neural networks` - Neural network architectures
   - `deep learning` - Deep learning techniques
   - `natural language processing` - NLP papers
   - `computer vision` - CV and image processing
   - `reinforcement learning` - RL and agents
   - `transformers` - Transformer models
   - `large language models` - LLM papers
   - `diffusion models` - Image generation
   - `graph neural networks` - GNN papers
   - `federated learning` - Distributed ML

4. **Click: '🔄 Rebuild Index'**

5. **Wait for completion** - You'll see:
   ```
   ✅ Index rebuilt successfully!
   
   📚 Indexed 10 files:
     📄 8 Markdown files
     📝 2 Text files
     📚 arXiv papers for: 'your query here'
   ```

6. **Test it:** Search for topics related to your arXiv query

---

## 📋 Method 2: Using the API

### PowerShell Command:

```powershell
# Simple version
Invoke-WebRequest -Method POST `
  -Uri "http://localhost:8000/index?arxiv_query=transformers" `
  -UseBasicParsing

# With URL encoding for multi-word queries
$query = "natural language processing"
$encoded = [System.Web.HttpUtility]::UrlEncode($query)
Invoke-WebRequest -Method POST `
  -Uri "http://localhost:8000/index?arxiv_query=$encoded" `
  -UseBasicParsing
```

### cURL Command:

```bash
# For single word
curl -X POST "http://localhost:8000/index?arxiv_query=transformers"

# For multi-word (URL encoded)
curl -X POST "http://localhost:8000/index?arxiv_query=neural%20networks"
```

---

## 📋 Method 3: Using Python

### Quick Script:

```python
import requests

# Rebuild with custom arXiv query
response = requests.post(
    "http://localhost:8000/index",
    params={
        "docs_dir": "data/docs",
        "arxiv_query": "deep learning"
    },
    timeout=60
)

print(response.json())
# Output: {'status': 'indexed', 'docs_dir': 'data/docs', 
#          'urls': [], 'arxiv_query': 'deep learning'}
```

### Programmatic Approach:

```python
from orchestrate import build_index

# Direct function call
build_index(
    docs_dir="data/docs",
    urls=None,
    arxiv_query="computer vision"
)
```

---

## 🔧 Advanced: Modify arXiv Behavior

### Change Number of Papers Fetched:

Edit `orchestrate.py`:

```python
def build_index(docs_dir="data/docs", urls=None, arxiv_query=None):
    # ... existing code ...
    
    # Change from 5 to 10 papers
    arxiv_results = search_arxiv(arxiv_query, max_results=10)  # ← Change here
```

Or set environment variable in `.env`:

```env
ARXIV_MAX_RESULTS=10
```

### Search Multiple Topics:

Create a custom script:

```python
from ingestors.arxiv import search_arxiv
from vector.embed import encode
from vector.milvus_store import upsert

# Fetch papers from multiple topics
topics = ["neural networks", "transformers", "computer vision"]
all_papers = []

for topic in topics:
    papers = search_arxiv(topic, max_results=3)
    all_papers.extend(papers)
    print(f"Fetched {len(papers)} papers for: {topic}")

# Index them
if all_papers:
    embs = encode([p["text"] for p in all_papers])
    upsert(all_papers, embs)
    print(f"Indexed {len(all_papers)} total papers!")
```

---

## 🧪 Testing Your arXiv Integration

### 1. Verify arXiv API Works:

```powershell
py test_arxiv_quick.py
```

This will:
- Test connection to arXiv API
- Show what papers would be indexed
- Explain how the system works

### 2. Check What's Currently Indexed:

```python
from vector.milvus_store import connect

collection = connect()
collection.load()
total = collection.num_entities
print(f"Total chunks indexed: {total}")
```

### 3. Search for arXiv Content:

After rebuilding with a specific topic (e.g., "transformers"):

1. Go to http://localhost:8501
2. Search: "What are transformers in machine learning?"
3. Look for sources tagged with `arxiv` in the results
4. Check the "📚 arXiv Papers" category in the visualization

---

## 📊 How to See arXiv Results

### In the UI:

After searching, you'll see:

```
🔍 Retrieval Search Path
┌─────────────────────────────────────────────┐
│ ⚡ Query Processing Pipeline ⚡             │
│ Query → Embedding → Vector Search →        │
│ Multi-Source → Filtering → Synthesis       │
└─────────────────────────────────────────────┘

📊 Source Breakdown:
┌──────────────┬──────────────┬──────────────┐
│ 📄 Docs: 3   │ 🌐 Web: 0    │ 📚 arXiv: 3  │
│ 50% results  │ 0% results   │ 50% results  │
└──────────────┴──────────────┴──────────────┘

📚 Retrieved Sources by Category

#### 📚 arXiv Papers
📄 arxiv | 🟢 High Relevance | Score: 0.825
  Source Path: arxiv
  Retrieved Text: "Attention Is All You Need..."
  
  Retrieval Flow:
  📚 arXiv API → Paper Search → Title Extraction 
  → Embedding → Milvus Vector DB → Search Result
```

---

## 💡 Tips & Best Practices

### ✅ Good arXiv Queries:
- Specific topics: "transformers", "BERT", "GPT"
- Research areas: "computer vision", "NLP"
- Techniques: "attention mechanisms", "contrastive learning"

### ❌ Avoid:
- Too broad: "AI", "machine learning" (gets generic results)
- Too specific: "BERT-base-uncased layer 12" (may get no results)
- Non-technical: "how to code" (arXiv is academic papers)

### 🔄 When to Rebuild:
- When you need papers on a new topic
- When you want fresh papers (arXiv updates constantly)
- After adding new local documents
- When switching research focus

### 🎯 Optimal Workflow:
1. **Decide your research topic** (e.g., "transformers")
2. **Set arXiv query** to that topic
3. **Rebuild index** (gets latest papers)
4. **Add your own notes/docs** to data/docs/
5. **Query** - system searches both your docs + arXiv papers!

---

## 🚨 Troubleshooting

### Problem: No arXiv papers in results

**Solution:**
1. Rebuild the index first (arXiv fetches during build)
2. Make sure your search query relates to the arXiv topic
3. Check if arXiv API is accessible (test with `py test_arxiv_quick.py`)

### Problem: Wrong papers being indexed

**Solution:**
- Be more specific with your arXiv query
- Use exact terms from paper titles
- Try different query formulations

### Problem: arXiv API timeout/error

**Solution:**
- Check internet connection
- arXiv may be rate-limiting (wait a minute)
- Try with fewer papers (reduce max_results)

---

## 📚 Example Workflows

### Workflow 1: Research Assistant for Deep Learning

```
1. Set arXiv query: "deep learning"
2. Rebuild index
3. Add your own notes to data/docs/
4. Query: "What are the latest advances in deep learning?"
5. Get answers combining your notes + arXiv papers!
```

### Workflow 2: Multi-Topic Knowledge Base

```python
# Custom script for multiple topics
topics = [
    "neural networks",
    "natural language processing", 
    "computer vision"
]

for topic in topics:
    build_index(arxiv_query=topic)
    print(f"Indexed papers for: {topic}")
```

### Workflow 3: Domain-Specific Assistant

```
1. Set arXiv query: "medical imaging"
2. Add your medical documentation to data/docs/
3. Rebuild index
4. Query: "How is deep learning used in medical imaging?"
5. Get research-backed answers!
```

---

## 🎓 Understanding the Flow

```
┌─────────────────────────────────────────────────────┐
│ YOU TYPE: "transformers" in arXiv Search Query      │
└─────────────────┬───────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────┐
│ CLICK: "Rebuild Index"                              │
└─────────────────┬───────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────┐
│ SYSTEM: Searches arXiv API                          │
│ Query: "transformers"                               │
│ Results: 5 latest papers about transformers         │
└─────────────────┬───────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────┐
│ EXTRACTION: Gets paper titles                       │
│ 1. "Attention Is All You Need"                      │
│ 2. "BERT: Pre-training of Deep Bidirectional..."    │
│ 3. "GPT-3: Language Models are Few-Shot..."         │
│ etc.                                                │
└─────────────────┬───────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────┐
│ EMBEDDING: Converts to 384-dim vectors             │
│ Title → [0.23, -0.45, 0.67, ...] (384 numbers)     │
└─────────────────┬───────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────┐
│ STORAGE: Saved in Milvus with tag "source: arxiv"  │
└─────────────────┬───────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────┐
│ NOW WHEN YOU QUERY: "what are transformers?"       │
│ → System searches Milvus                           │
│ → Finds matching arXiv paper titles                │
│ → Returns them as sources!                         │
└─────────────────────────────────────────────────────┘
```

---

## ✅ Quick Reference

| What You Want | What To Do |
|---------------|------------|
| Load new arXiv papers | Rebuild index with desired query |
| Change topic | Update arXiv query, rebuild |
| Get more papers | Increase `ARXIV_MAX_RESULTS` in .env |
| Multiple topics | Run rebuild multiple times or use custom script |
| Test arXiv | Run `py test_arxiv_quick.py` |
| See what's indexed | Check rebuild feedback in UI |
| Find arXiv in results | Look for "📚 arXiv Papers" category |

---

**🎯 Remember:** arXiv papers are fetched during **INDEX BUILD**, not during queries. Always rebuild when you want new papers!
