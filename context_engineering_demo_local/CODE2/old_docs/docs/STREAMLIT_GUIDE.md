# [UI] Streamlit UI Guide

## [START] Quick Start

### 1. Install Streamlit
```powershell
pip install streamlit
```

### 2. Start the Backend API
In one terminal:
```powershell
cd context_engineering_demo_local
uvicorn app.app:app --reload --port 8000
```

### 3. Launch Streamlit UI
In another terminal:
```powershell
cd context_engineering_demo_local
streamlit run app_ui.py
```

The UI will automatically open in your browser at `http://localhost:8501`

---

## [TARGET] Features

### [CHAT] **Chat Tab**
- **Query Input**: Ask questions in natural language
- **Example Queries**: Click pre-made examples to try
- **Answer Display**: See synthesized answers with formatting
- **Source Citations**: View all retrieved sources with relevance scores
- **Real-time Processing**: Watch the system work with spinner indicators

### [DOCS] **Sources Tab**
- **Document Browser**: See all indexed markdown files
- **File Preview**: View first 500 characters of each document
- **File Metadata**: Check file sizes and statistics

### [BRAIN] **Memory Tab**
- **Conversation History**: View past Q&A for current user
- **User Filtering**: Each user has their own conversation log
- **Clear Memory**: Delete your conversation history
- **Recent First**: Newest conversations shown at top

### [STATS] **Stats Tab**
- **Document Count**: Number of indexed files
- **Conversation Count**: Total queries across all users
- **Milvus Status**: Vector DB connection status
- **System Info**: Dependencies and API endpoints
- **Quick Test**: Verify API connectivity

---

## [SETTINGS] Sidebar Features

### [API] **API Status**
- Real-time connection indicator
- Green [OK] = Connected
- Red [ERROR] = Disconnected (shows how to start API)

### [INDEX] **Index Management**
- **Rebuild Index**: Click to re-index all documents
- Useful after uploading new files
- Shows success/error messages

### [DOC] **Document Upload**
- Drag & drop .md or .txt files
- Files saved to `data/docs/`
- Reminder to rebuild index after upload

### [CONTROL] **Query Settings**
- **User ID**: Change your identifier (affects memory)
- **Max Sources**: Adjust number of sources to retrieve (3-12)

---

## [UI] UI Customization

### Color Scheme
The UI uses a purple gradient theme. To customize, edit the `<style>` section in `app_ui.py`:

```python
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        ...
    }
</style>
""", unsafe_allow_html=True)
```

### Layout
Change from wide to centered:
```python
st.set_page_config(layout="centered")  # or "wide"
```

---

## [WRITE] Usage Examples

### Example 1: Basic Query
1. Navigate to **[CHAT] Chat** tab
2. Type: "What are RAG best practices?"
3. Click **[START] Submit**
4. View answer and sources

### Example 2: Upload & Query New Document
1. Go to sidebar → **[DOC] Upload Documents**
2. Upload a .md file about "Vector Databases"
3. Click **[REBUILD] Rebuild Index** (wait ~5-10 seconds)
4. Ask: "Tell me about vector databases"
5. See your uploaded content in the sources!

### Example 3: Check Conversation History
1. Go to **[BRAIN] Memory** tab
2. See all your past questions and answers
3. Change User ID in sidebar to see different user's history
4. Click **[DELETE] Clear My Memory** to reset

### Example 4: Browse Indexed Documents
1. Navigate to **[DOCS] Sources** tab
2. Click any document to expand preview
3. See file size and content preview

---

## [TOOL] Troubleshooting

### "Cannot connect to API"
**Problem:** Streamlit can't reach the FastAPI backend

**Solution:**
```powershell
# Start the API first
uvicorn app.app:app --reload --port 8000

# Then start Streamlit in another terminal
streamlit run app_ui.py
```

### "No sources retrieved"
**Problem:** Index is empty or not built

**Solution:**
1. Click **[REBUILD] Rebuild Index** in sidebar
2. Wait for success message
3. Try query again

### "Port 8501 already in use"
**Problem:** Another Streamlit instance is running

**Solution:**
```powershell
# Use a different port
streamlit run app_ui.py --server.port 8502
```

### "Milvus Offline"
**Problem:** Vector database not running

**Solution:**
```powershell
# Start Docker Desktop first, then:
docker compose up -d

# Wait 30 seconds, then refresh Streamlit
```

---

## [START] Advanced Features

### Multiple Users
Each user ID gets their own memory:
1. Change "User ID" in sidebar
2. Ask questions
3. Switch to different user ID
4. See separate conversation histories

### Batch Upload
Upload multiple documents:
1. Upload first file → Success
2. Upload second file → Success
3. Upload third file → Success
4. Click **[REBUILD] Rebuild Index** once
5. All files are now indexed!

### Export Conversations
Memory is stored in `memory.jsonl`:
```powershell
# View all conversations
Get-Content memory.jsonl

# Filter by user
Get-Content memory.jsonl | Select-String "harish"
```

---

## [STATS] Performance Tips

### Faster Responses
- Reduce **Max Sources** slider (3-4 instead of 6)
- Keep documents under 10MB total
- Use shorter queries

### Better Accuracy
- Increase **Max Sources** to 8-10
- Upload more diverse documents
- Rebuild index after adding documents

---

## [TARGET] Keyboard Shortcuts

- `Enter` in query box = Submit
- `Ctrl+R` = Refresh page
- `Ctrl+Click` on expandable = Open in new state

---

## [REBUILD] Development Mode

Run with auto-reload:
```powershell
streamlit run app_ui.py --server.runOnSave true
```

Edit `app_ui.py` and save → UI auto-updates!

---

## 📱 Mobile Access

Streamlit works on mobile browsers:
1. Find your local IP: `ipconfig` (look for IPv4)
2. Start Streamlit: `streamlit run app_ui.py --server.address 0.0.0.0`
3. Access from phone: `http://YOUR_IP:8501`

---

## 🎓 Next Steps

### Add Authentication
Install streamlit-authenticator:
```powershell
pip install streamlit-authenticator
```

Add login before main content in `app_ui.py`

### Add Charts
Install plotly:
```powershell
pip install plotly
```

Visualize source scores, query history, etc.

### Add Export
```python
import pandas as pd

# Export memory to CSV
if st.button("📥 Export Conversations"):
    df = pd.DataFrame(user_entries)
    st.download_button("Download", df.to_csv(), "conversations.csv")
```

---

## [DOCS] Resources

- **Streamlit Docs**: https://docs.streamlit.io/
- **Component Gallery**: https://streamlit.io/components
- **Themes**: https://docs.streamlit.io/library/advanced-features/theming

---

## [OK] Checklist

Before running:
- [x] Install Streamlit: `pip install streamlit`
- [x] Start Docker Desktop
- [x] Start Milvus: `docker compose up -d`
- [x] Start FastAPI: `uvicorn app.app:app --reload --port 8000`
- [x] Build Index: Click **[REBUILD] Rebuild Index** in UI
- [x] Ask questions!

---

**Enjoy your Context Engineering Assistant! [SUCCESS]**
