import streamlit as st
import requests
import json
from pathlib import Path
import time
import logging
from datetime import datetime

# Version info
VERSION = "1.0.0"
BUILD_DATE = datetime.now().strftime("%B %d, %Y")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app_ui.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="Context Engineering Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS - Sci-Fi Cyberpunk Theme
st.markdown("""
<style>
    /* Import futuristic font */
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;700;900&family=Rajdhani:wght@300;400;500;600;700&display=swap');
    
    * {
        font-family: 'Rajdhani', sans-serif;
    }
    
    h1, h2, h3 {
        font-family: 'Orbitron', sans-serif;
    }
    
    /* Main container with sci-fi background */
    .main {
        background: 
            radial-gradient(ellipse at top, #1a0033 0%, #000000 100%),
            repeating-linear-gradient(0deg, transparent, transparent 2px, rgba(0, 255, 255, 0.03) 2px, rgba(0, 255, 255, 0.03) 4px);
        color: #00ff88;
        position: relative;
    }
    
    /* Animated grid background */
    .main::before {
        content: '';
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background-image: 
            linear-gradient(rgba(0, 255, 255, 0.1) 1px, transparent 1px),
            linear-gradient(90deg, rgba(0, 255, 255, 0.1) 1px, transparent 1px);
        background-size: 50px 50px;
        animation: gridScroll 20s linear infinite;
        pointer-events: none;
        z-index: 0;
    }
    
    @keyframes gridScroll {
        0% { transform: perspective(500px) rotateX(60deg) translateY(0); }
        100% { transform: perspective(500px) rotateX(60deg) translateY(50px); }
    }
    
    /* Glowing sci-fi header */
    .main-header {
        font-size: 4rem;
        font-weight: 900;
        background: linear-gradient(135deg, #00ffff 0%, #00ff88 50%, #ff00ff 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
        letter-spacing: 3px;
        text-align: center;
        text-transform: uppercase;
        filter: drop-shadow(0 0 20px rgba(0, 255, 255, 0.8));
        animation: glowPulse 3s ease-in-out infinite;
    }
    
    @keyframes glowPulse {
        0%, 100% { filter: drop-shadow(0 0 20px rgba(0, 255, 255, 0.8)); }
        50% { filter: drop-shadow(0 0 30px rgba(0, 255, 255, 1)) drop-shadow(0 0 40px rgba(255, 0, 255, 0.5)); }
    }
    
    .creator-badge {
        font-size: 1.1rem;
        color: #00ffff;
        font-weight: 600;
        margin-top: -0.5rem;
        margin-bottom: 0.5rem;
        text-align: center;
        letter-spacing: 2px;
        text-transform: uppercase;
        text-shadow: 0 0 10px rgba(0, 255, 255, 0.8);
        font-family: 'Orbitron', sans-serif;
    }
    
    .version-info {
        text-align: center;
        font-size: 0.9rem;
        color: #ff00ff;
        margin-top: 0;
        margin-bottom: 2rem;
        font-family: 'Rajdhani', monospace;
        letter-spacing: 1px;
    }
    
    .version-badge {
        display: inline-block;
        background: linear-gradient(135deg, #00ffff 0%, #ff00ff 100%);
        color: #000;
        padding: 4px 14px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 700;
        margin: 0 8px;
        font-family: 'Orbitron', sans-serif;
        box-shadow: 0 0 15px rgba(0, 255, 255, 0.6);
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    /* Holographic card design */
    .source-box {
        background: linear-gradient(135deg, rgba(0, 255, 255, 0.05) 0%, rgba(255, 0, 255, 0.05) 100%);
        backdrop-filter: blur(10px);
        padding: 1.5rem;
        border-radius: 0;
        border: 2px solid;
        border-image: linear-gradient(135deg, #00ffff, #ff00ff) 1;
        margin: 1rem 0;
        box-shadow: 
            0 0 20px rgba(0, 255, 255, 0.3),
            inset 0 0 20px rgba(0, 255, 255, 0.1);
        position: relative;
        overflow: hidden;
        transition: all 0.3s ease;
    }
    
    .source-box::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: linear-gradient(45deg, transparent, rgba(0, 255, 255, 0.1), transparent);
        animation: hologramScan 3s linear infinite;
    }
    
    @keyframes hologramScan {
        0% { transform: translateX(-100%) translateY(-100%) rotate(45deg); }
        100% { transform: translateX(100%) translateY(100%) rotate(45deg); }
    }
    
    .source-box:hover {
        border-image: linear-gradient(135deg, #ff00ff, #00ffff) 1;
        box-shadow: 
            0 0 30px rgba(255, 0, 255, 0.5),
            inset 0 0 30px rgba(255, 0, 255, 0.1);
        transform: translateY(-3px) scale(1.01);
    }
    
    /* Cyberpunk memory entries */
    .memory-entry {
        background: linear-gradient(135deg, rgba(0, 255, 136, 0.1) 0%, rgba(0, 255, 255, 0.1) 100%);
        backdrop-filter: blur(10px);
        padding: 1.2rem;
        border-radius: 0;
        margin: 0.8rem 0;
        border-left: 4px solid #00ff88;
        border-right: 1px solid rgba(0, 255, 136, 0.3);
        box-shadow: 
            -4px 0 15px rgba(0, 255, 136, 0.4),
            0 0 20px rgba(0, 0, 0, 0.5);
        position: relative;
    }
    
    .memory-entry::after {
        content: '◢';
        position: absolute;
        right: 10px;
        top: 10px;
        color: #00ff88;
        font-size: 1.5rem;
        opacity: 0.3;
    }
    
    /* Neon button styling */
    .stButton>button {
        width: 100%;
        background: transparent;
        color: #00ffff;
        border: 2px solid #00ffff;
        border-radius: 0;
        padding: 0.75rem 1.5rem;
        font-weight: 700;
        font-size: 1rem;
        text-transform: uppercase;
        letter-spacing: 2px;
        transition: all 0.3s ease;
        box-shadow: 
            0 0 10px rgba(0, 255, 255, 0.5),
            inset 0 0 10px rgba(0, 255, 255, 0.1);
        position: relative;
        overflow: hidden;
        font-family: 'Orbitron', sans-serif;
    }
    
    .stButton>button::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(0, 255, 255, 0.3), transparent);
        transition: left 0.5s;
    }
    
    .stButton>button:hover::before {
        left: 100%;
    }
    
    .stButton>button:hover {
        background: rgba(0, 255, 255, 0.2);
        box-shadow: 
            0 0 20px rgba(0, 255, 255, 0.8),
            inset 0 0 20px rgba(0, 255, 255, 0.2);
        transform: translateY(-2px);
        color: #ffffff;
    }
    
    /* Sidebar cyberpunk styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0a0015 0%, #1a0033 100%);
        border-right: 2px solid rgba(0, 255, 255, 0.3);
        box-shadow: 5px 0 20px rgba(0, 255, 255, 0.2);
    }
    
    [data-testid="stSidebar"] * {
        color: #00ff88;
    }
    
    /* Futuristic tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(0, 0, 0, 0.5);
        padding: 0.5rem;
        border: 1px solid rgba(0, 255, 255, 0.3);
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border: 1px solid rgba(0, 255, 255, 0.3);
        color: #00ffff;
        font-weight: 700;
        padding: 0.75rem 1.5rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        transition: all 0.3s ease;
        font-family: 'Orbitron', sans-serif;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, rgba(0, 255, 255, 0.2) 0%, rgba(255, 0, 255, 0.2) 100%);
        border: 2px solid #00ffff;
        color: white;
        box-shadow: 0 0 20px rgba(0, 255, 255, 0.6);
    }
    
    /* Sci-fi input fields */
    .stTextInput>div>div>input, .stTextArea>div>div>textarea {
        background: rgba(0, 0, 0, 0.7);
        border: 2px solid rgba(0, 255, 255, 0.3);
        border-radius: 0;
        color: #00ff88;
        padding: 0.75rem;
        font-family: 'Rajdhani', sans-serif;
        font-size: 1rem;
    }
    
    .stTextInput>div>div>input:focus, .stTextArea>div>div>textarea:focus {
        border: 2px solid #00ffff;
        box-shadow: 0 0 15px rgba(0, 255, 255, 0.5);
        background: rgba(0, 255, 255, 0.05);
    }
    
    /* Alert boxes with neon effect */
    .stSuccess, .stInfo, .stWarning {
        background: rgba(0, 0, 0, 0.7);
        backdrop-filter: blur(10px);
        border-radius: 0;
        padding: 1rem;
        border-left: 4px solid #00ff88;
        box-shadow: -4px 0 15px rgba(0, 255, 136, 0.4);
    }
    
    /* Holographic metrics */
    [data-testid="stMetricValue"] {
        font-size: 2.5rem;
        font-weight: 900;
        background: linear-gradient(135deg, #00ffff 0%, #00ff88 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-family: 'Orbitron', sans-serif;
        filter: drop-shadow(0 0 10px rgba(0, 255, 255, 0.8));
    }
    
    /* Code blocks terminal style */
    .stCodeBlock {
        background: rgba(0, 0, 0, 0.8);
        border-radius: 0;
        border: 1px solid rgba(0, 255, 255, 0.3);
        box-shadow: 0 0 10px rgba(0, 255, 255, 0.2);
    }
    
    /* Cyberpunk scrollbar */
    ::-webkit-scrollbar {
        width: 12px;
        height: 12px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(0, 0, 0, 0.8);
        border-left: 1px solid rgba(0, 255, 255, 0.2);
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #00ffff 0%, #00ff88 100%);
        border-radius: 0;
        box-shadow: 0 0 10px rgba(0, 255, 255, 0.5);
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(180deg, #00ff88 0%, #ff00ff 100%);
        box-shadow: 0 0 20px rgba(255, 0, 255, 0.8);
    }
    
    /* Scanning line effect */
    @keyframes scanline {
        0% { top: 0%; }
        100% { top: 100%; }
    }
    
    /* Glitch effect for headers */
    @keyframes glitch {
        0%, 100% { transform: translate(0); }
        20% { transform: translate(-2px, 2px); }
        40% { transform: translate(-2px, -2px); }
        60% { transform: translate(2px, 2px); }
        80% { transform: translate(2px, -2px); }
    }
</style>
""", unsafe_allow_html=True)

# API endpoint
API_URL = "http://localhost:8000"

# Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/artificial-intelligence.png", width=80)
    st.markdown("## ⚙️ Settings")
    
    # API Status Check
    try:
        logger.info("Checking API connection...")
        response = requests.get(f"{API_URL}/", timeout=2)
        if response.status_code == 200:
            st.success("✅ API Connected")
            logger.info("API connection successful")
        else:
            st.error("❌ API Error")
            logger.error(f"API returned status code: {response.status_code}")
    except Exception as e:
        st.error("❌ API Offline")
        st.info("Start API: `uvicorn app.app:app --reload --port 8000`")
        logger.error(f"API connection failed: {type(e).__name__} - {str(e)}")
    
    st.markdown("---")
    
    # Index Management
    st.markdown("### 🗂️ Index Management")
    
    if st.button("🔄 Rebuild Index"):
        with st.spinner("Rebuilding index..."):
            try:
                logger.info("Starting index rebuild...")
                response = requests.post(
                    f"{API_URL}/index",
                    params={"docs_dir": "data/docs"}
                )
                if response.status_code == 200:
                    st.success("✅ Index rebuilt successfully!")
                    logger.info("Index rebuild completed successfully")
                else:
                    st.error(f"❌ Error: {response.text}")
                    logger.error(f"Index rebuild failed with status {response.status_code}: {response.text}")
            except Exception as e:
                st.error(f"❌ Failed to rebuild index: {e}")
                logger.error(f"Index rebuild exception: {type(e).__name__} - {str(e)}", exc_info=True)
    
    # Document Upload
    st.markdown("### 📄 Upload Documents")
    uploaded_file = st.file_uploader(
        "Upload markdown file",
        type=["md", "txt"],
        help="Upload .md or .txt files to add to the knowledge base"
    )
    
    if uploaded_file:
        try:
            logger.info(f"Uploading file: {uploaded_file.name}")
            docs_dir = Path("data/docs")
            docs_dir.mkdir(parents=True, exist_ok=True)
            
            file_path = docs_dir / uploaded_file.name
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            st.success(f"✅ Uploaded: {uploaded_file.name}")
            st.info("💡 Click 'Rebuild Index' to include this file")
            logger.info(f"File uploaded successfully: {file_path}")
        except Exception as e:
            st.error(f"❌ Upload failed: {e}")
            logger.error(f"File upload error: {type(e).__name__} - {str(e)}", exc_info=True)
    
    st.markdown("---")
    
    # Configuration
    st.markdown("### 🎛️ Query Settings")
    user_id = st.text_input("User ID", value="harish", help="Your user identifier for memory")
    top_k = st.slider("Max Sources", 3, 12, 6, help="Number of sources to retrieve")
    
    st.markdown("---")
    
    # Info
    st.markdown("### ℹ️ About")
    st.markdown("""
    **Context Engineering Assistant**
    
    Multi-source RAG system with:
    - 📚 Document search
    - 🌐 Web scraping
    - 📄 arXiv papers
    - 🧠 Memory system
    """)

# Main content
st.markdown('<h1 class="main-header">🧠 Context Engineering Assistant</h1>', unsafe_allow_html=True)
st.markdown(f'<p class="creator-badge">Built by <strong>Harish Kumar</strong> | {BUILD_DATE}</p>', unsafe_allow_html=True)
st.markdown(f'<p class="version-info"><span class="version-badge">v{VERSION}</span></p>', unsafe_allow_html=True)

# Create tabs
tab1, tab2, tab3, tab4 = st.tabs(["💬 Chat", "📚 Sources", "🧠 Memory", "📊 Stats"])

with tab1:
    st.markdown("### Ask a Question")
    
    # Query input
    col1, col2 = st.columns([5, 1])
    with col1:
        query = st.text_input(
            "Your question:",
            placeholder="e.g., What are best practices for RAG systems?",
            label_visibility="collapsed"
        )
    with col2:
        submit = st.button("🚀 Submit", use_container_width=True)
    
    # Example queries
    st.markdown("**💡 Example queries:**")
    examples = [
        "What are the main types of machine learning?",
        "How do I optimize database queries?",
        "Explain Python error handling best practices",
        "What HTTP status codes should I use for APIs?",
        "How does overfitting happen in ML models?",
        "What are REST API versioning strategies?",
        "Explain database indexing strategies",
        "How to implement proper logging in Python?"
    ]
    
    cols = st.columns(2)
    for idx, example in enumerate(examples[:6]):  # Show first 6 examples
        with cols[idx % 2]:
            if st.button(f"📝 {example}", key=f"ex_{idx}", use_container_width=True):
                query = example
                submit = True
    
    # Process query
    if submit and query:
        with st.spinner("🔍 Searching and synthesizing..."):
            try:
                logger.info(f"Processing query: {query[:100]}... (user: {user_id})")
                response = requests.get(
                    f"{API_URL}/ask",
                    params={"q": query, "user": user_id},
                    timeout=30
                )
                
                if response.status_code == 200:
                    data = response.json()
                    logger.info(f"Query successful. Retrieved {len(data.get('sources', []))} sources")
                    
                    # Display answer
                    st.markdown("### ✅ Answer")
                    st.markdown(data.get("answer", "No answer returned."))
                    
                    # Display sources
                    st.markdown("### 📚 Retrieved Sources")
                    sources = data.get("sources", [])
                    
                    if sources:
                        for idx, src in enumerate(sources[:top_k], 1):
                            with st.expander(f"📄 Source {idx}: {src.get('source', 'Unknown')} (Score: {src.get('score', 0):.3f})"):
                                st.markdown(f"**Text:** {src.get('text', 'N/A')}")
                    else:
                        st.info("No sources retrieved. Try rebuilding the index.")
                        logger.warning("No sources retrieved for query")
                    
                else:
                    st.error(f"❌ API Error: {response.status_code}")
                    st.code(response.text)
                    logger.error(f"Query failed with status {response.status_code}: {response.text}")
                    
            except requests.exceptions.ConnectionError as e:
                st.error("❌ Cannot connect to API. Make sure FastAPI is running.")
                st.code("uvicorn app.app:app --reload --port 8000")
                logger.error(f"API connection error during query: {str(e)}")
            except Exception as e:
                st.error(f"❌ Error: {e}")
                logger.error(f"Query exception: {type(e).__name__} - {str(e)}", exc_info=True)

with tab2:
    st.markdown("### 📚 All Indexed Sources")
    
    docs_dir = Path("data/docs")
    if docs_dir.exists():
        md_files = list(docs_dir.glob("*.md"))
        
        if md_files:
            st.info(f"Found {len(md_files)} document(s)")
            
            for file in md_files:
                with st.expander(f"📄 {file.name}"):
                    try:
                        content = file.read_text(encoding='utf-8')
                        st.markdown(f"**Size:** {len(content)} characters")
                        st.markdown("**Preview:**")
                        st.code(content[:500] + "..." if len(content) > 500 else content)
                    except Exception as e:
                        st.error(f"Error reading file: {e}")
        else:
            st.warning("No documents found in data/docs/")
    else:
        st.warning("Documents directory not found")

with tab3:
    st.markdown("### 🧠 Conversation Memory")
    
    memory_file = Path("memory.jsonl")
    
    if memory_file.exists():
        try:
            logger.info(f"Reading memory for user: {user_id}")
            with open(memory_file, 'r', encoding='utf-8') as f:
                entries = [json.loads(line) for line in f if line.strip()]
            
            # Filter by user
            user_entries = [e for e in entries if e.get('user') == user_id]
            logger.info(f"Found {len(user_entries)} memory entries for user: {user_id}")
            
            if user_entries:
                st.info(f"Found {len(user_entries)} conversation(s) for user: {user_id}")
                
                # Display in reverse (newest first)
                for idx, entry in enumerate(reversed(user_entries[-10:]), 1):
                    st.markdown(f'<div class="memory-entry">', unsafe_allow_html=True)
                    st.markdown(f"**Q{idx}:** {entry.get('message', 'N/A')}")
                    with st.expander("View Answer"):
                        st.markdown(entry.get('response', 'N/A'))
                    st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.info(f"No conversations found for user: {user_id}")
                
        except Exception as e:
            st.error(f"Error reading memory: {e}")
            logger.error(f"Memory read error: {type(e).__name__} - {str(e)}", exc_info=True)
    else:
        st.info("No memory file found. Ask a question to start building memory!")
    
    # Clear memory button
    if st.button("🗑️ Clear My Memory"):
        if memory_file.exists():
            # Keep other users' data, remove only current user
            try:
                logger.info(f"Clearing memory for user: {user_id}")
                with open(memory_file, 'r', encoding='utf-8') as f:
                    entries = [json.loads(line) for line in f if line.strip()]
                
                # Filter out current user
                remaining = [e for e in entries if e.get('user') != user_id]
                
                with open(memory_file, 'w', encoding='utf-8') as f:
                    for entry in remaining:
                        f.write(json.dumps(entry) + '\n')
                
                st.success(f"✅ Cleared memory for user: {user_id}")
                logger.info(f"Memory cleared successfully for user: {user_id}")
                time.sleep(1)
                st.rerun()
            except Exception as e:
                st.error(f"Error clearing memory: {e}")
                logger.error(f"Memory clear error: {type(e).__name__} - {str(e)}", exc_info=True)

with tab4:
    st.markdown("### 📊 System Statistics")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        docs_dir = Path("data/docs")
        doc_count = len(list(docs_dir.glob("*.md"))) if docs_dir.exists() else 0
        st.metric("📄 Documents", doc_count)
    
    with col2:
        memory_file = Path("memory.jsonl")
        if memory_file.exists():
            with open(memory_file, 'r') as f:
                memory_count = sum(1 for line in f if line.strip())
        else:
            memory_count = 0
        st.metric("💬 Total Conversations", memory_count)
    
    with col3:
        # Check if Milvus is accessible
        try:
            logger.info("Checking Milvus connection...")
            from vector.milvus_store import connect
            connect()
            milvus_status = "✅ Connected"
            logger.info("Milvus connection successful")
        except Exception as e:
            milvus_status = "❌ Offline"
            logger.warning(f"Milvus connection failed: {type(e).__name__} - {str(e)}")
        st.metric("🗄️ Milvus Status", milvus_status)
    
    st.markdown("---")
    
    # System info
    st.markdown("### 🛠️ System Information")
    
    info_col1, info_col2 = st.columns(2)
    
    with info_col1:
        st.markdown("**📦 Dependencies:**")
        st.code("""
✓ Milvus (Vector DB)
✓ SentenceTransformers
✓ FastAPI
✓ Streamlit
✓ CrewAI (optional)
✓ Firecrawl (optional)
✓ Zep (optional)
        """)
    
    with info_col2:
        st.markdown("**🔗 Endpoints:**")
        st.code("""
GET  /          - API info
POST /index     - Rebuild index
GET  /ask       - Query system
        """)
    
    # Quick test
    st.markdown("### 🔬 Quick Test")
    if st.button("🧪 Test API Connection"):
        try:
            logger.info("Running API connection test...")
            response = requests.get(f"{API_URL}/")
            st.json(response.json())
            st.success("✅ API is working!")
            logger.info("API test successful")
        except Exception as e:
            st.error(f"❌ API test failed: {e}")
            logger.error(f"API test error: {type(e).__name__} - {str(e)}", exc_info=True)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>🧠 Context Engineering Assistant | Powered by Milvus, SentenceTransformers & FastAPI</p>
    <p>📚 <a href='https://www.dailydoseofds.com/p/building-a-context-engineering-workflow/' target='_blank'>Learn More</a></p>
</div>
""", unsafe_allow_html=True)

# Log session end
logger.info("Streamlit session rendered successfully")
