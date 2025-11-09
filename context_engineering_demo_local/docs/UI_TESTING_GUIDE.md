# UI Testing Guide

## [DOC] Sample Data Created

Four comprehensive documents have been added to `data/docs/`:

1. **machine_learning_basics.md** - Introduction to ML, types of learning, algorithms, best practices
2. **python_best_practices.md** - Code style, testing, error handling, security, logging
3. **database_optimization.md** - Indexing, query optimization, caching, scaling strategies
4. **api_design_principles.md** - REST best practices, versioning, authentication, error handling

## [TEST] Sample Test Queries

### Machine Learning Questions
```
What are the main types of machine learning?
How does overfitting happen in ML models?
What is supervised learning used for?
Explain reinforcement learning applications
What are common machine learning algorithms?
What metrics should I use for ML model evaluation?
How do I handle imbalanced data in machine learning?
```

### Python Development Questions
```
Explain Python error handling best practices
How to implement proper logging in Python?
What are PEP 8 naming conventions?
How should I structure a Python project?
What are type hints in Python?
How to use context managers in Python?
What testing framework should I use for Python?
Explain virtual environments in Python
```

### Database Questions
```
How do I optimize database queries?
Explain database indexing strategies
What are B-Tree indexes used for?
When should I denormalize my database?
How does connection pooling work?
What is database partitioning?
How to monitor slow queries?
Explain ACID properties
```

### API Design Questions
```
What HTTP status codes should I use for APIs?
What are REST API versioning strategies?
How to implement API authentication?
Explain API rate limiting strategies
What is idempotency in APIs?
How should I structure API error responses?
What is the difference between PUT and PATCH?
How to implement pagination in REST APIs?
```

### Cross-Topic Questions
```
How to optimize Python database queries?
What are best practices for logging errors in APIs?
How to implement caching for machine learning models?
Explain security best practices for Python APIs
What testing strategies work for database applications?
```

## [START] Testing Workflow

### 1. Initial Setup
```powershell
# Make sure both services are running
py -m uvicorn app.app:app --reload --port 8000  # Terminal 1
py -m streamlit run app_ui.py                    # Terminal 2
```

### 2. Build the Index
1. Open `http://localhost:8501`
2. Click **[REBUILD] Rebuild Index** in the sidebar
3. Wait for success message
4. Verify in Stats tab: Should show 7 documents (3 original + 4 new)

### 3. Test Example Queries
Click the example query buttons to test:
- "What are the main types of machine learning?"
- "How do I optimize database queries?"
- "Explain Python error handling best practices"
- "What HTTP status codes should I use for APIs?"
- "How does overfitting happen in ML models?"
- "What are REST API versioning strategies?"

### 4. Test Custom Queries
Type your own questions like:
- "Compare supervised and unsupervised learning"
- "What's the difference between normalization and denormalization?"
- "How to secure API endpoints?"
- "Best practices for Python testing"

### 5. Test Features

**Sources Tab:**
- View all 7 indexed documents
- Preview document contents
- Check metadata

**Memory Tab:**
- View conversation history
- Filter by user ID
- Test "Clear My Memory" button

**Stats Tab:**
- Check document count (should be 7)
- Verify conversation count
- Test Milvus connection status
- Click "Test API Connection"

### 6. Test File Upload
1. Create a new file `test.md`:
```markdown
# Testing Document
This is a test document for upload functionality.
It should be indexed and searchable.
```
2. Upload via sidebar
3. Click "Rebuild Index"
4. Ask: "What is in the testing document?"

### 7. Test Error Handling
- Try query without rebuilding index (should show "No sources")
- Stop FastAPI and refresh UI (should show API Offline)
- Try invalid queries (should handle gracefully)

## [STATS] Expected Results

### Successful Query Example
**Query:** "What are the main types of machine learning?"

**Expected Answer:** Should mention:
- Supervised Learning
- Unsupervised Learning
- Reinforcement Learning
- Examples of each type

**Expected Sources:** 
- `machine_learning_basics.md` with high score (>0.7)
- Related sections about ML types

### Document Count
After rebuilding index: **7 documents total**
- llm_ops.md (original)
- rag_tips.md (original)
- vector_search.md (original)
- machine_learning_basics.md (new)
- python_best_practices.md (new)
- database_optimization.md (new)
- api_design_principles.md (new)

### Memory Tracking
Each query should:
- Appear in Memory tab
- Show user ID
- Include question and answer
- Be retrievable by user filter

## 🐛 Troubleshooting

### No Sources Retrieved
1. Check if index was built: Click "Rebuild Index"
2. Verify documents exist in `data/docs/`
3. Check API is running on port 8000

### API Connection Failed
1. Start FastAPI: `py -m uvicorn app.app:app --reload --port 8000`
2. Check port 8000 is not in use
3. Look at terminal for error messages

### Milvus Offline
1. Start Docker Desktop
2. Run: `docker-compose up -d`
3. Wait 30 seconds for Milvus to initialize
4. Refresh UI

### Check Logs
View `app_ui.log` for detailed error information:
```powershell
Get-Content app_ui.log -Tail 50
```

## [TARGET] Quality Checks

[OK] **Relevance:** Answers should cite appropriate sources  
[OK] **Accuracy:** Information should match source documents  
[OK] **Coverage:** Should retrieve 3-6 relevant sources  
[OK] **Performance:** Queries should complete in <5 seconds  
[OK] **UI:** All tabs should work without errors  
[OK] **Memory:** Conversations should persist across queries  
[OK] **Logs:** All operations should be logged to `app_ui.log`  

## 📈 Advanced Testing

### Test Different User IDs
1. Change User ID in sidebar to "alice"
2. Ask a few questions
3. Switch to "bob"
4. Ask different questions
5. Go to Memory tab and switch between users
6. Each user should see only their history

### Test Source Filtering
1. Ask: "Explain database indexes"
2. Adjust "Max Sources" slider (3-12)
3. Re-submit query
4. Verify number of sources matches slider

### Load Testing
Run multiple queries rapidly:
- Check response times
- Monitor API logs
- Verify memory doesn't leak
- Ensure UI remains responsive

## 🎓 Sample Query Results

Here's what you should see for each example query:

**"What are the main types of machine learning?"**
→ Sources from `machine_learning_basics.md`
→ Mentions supervised, unsupervised, reinforcement learning

**"How do I optimize database queries?"**
→ Sources from `database_optimization.md`
→ Discusses EXPLAIN, indexes, query structure

**"Explain Python error handling best practices"**
→ Sources from `python_best_practices.md`
→ Covers try/except, specific exceptions, context managers

**"What HTTP status codes should I use for APIs?"**
→ Sources from `api_design_principles.md`
→ Lists 2xx, 4xx, 5xx codes with examples

Happy Testing! [START]
