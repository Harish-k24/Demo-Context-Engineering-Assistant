import streamlit as st
import requests
import json
from pathlib import Path
import time
import logging
from datetime import datetime

# Version info
VERSION = "1.1.0"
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

# Initialize session state
if 'query_history' not in st.session_state:
    st.session_state.query_history = []
if 'last_query_time' not in st.session_state:
    st.session_state.last_query_time = None
if 'last_sources_count' not in st.session_state:
    st.session_state.last_sources_count = 0
if 'theme' not in st.session_state:
    st.session_state.theme = 'dark'  # Default to dark theme
if 'analytics_data' not in st.session_state:
    st.session_state.analytics_data = []

# Dynamic Theme System
if st.session_state.theme == 'light':
    # Professional Light Theme
    st.markdown("""
<style>
    /* Import professional fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');
    
    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }
    
    h1, h2, h3 {
        font-family: 'Inter', sans-serif;
        font-weight: 600;
    }
    
    code, pre {
        font-family: 'JetBrains Mono', 'Courier New', monospace;
    }
    
    /* Main container - Clean professional light */
    .main {
        background: linear-gradient(135deg, #f8fafc 0%, #ffffff 100%);
        color: #0f172a;
        position: relative;
    }
    
    .main * {
        color: #1e293b;
    }
    
    .main h1, .main h2, .main h3, .main h4, .main h5, .main h6 {
        color: #0f172a !important;
    }
    
    .main p, .main span, .main div {
        color: #334155;
    }
    
    .main label {
        color: #475569 !important;
    }
    
    /* Subtle grid pattern */
    .main::before {
        content: '';
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background-image: 
            linear-gradient(rgba(66, 153, 225, 0.03) 1px, transparent 1px),
            linear-gradient(90deg, rgba(66, 153, 225, 0.03) 1px, transparent 1px);
        background-size: 20px 20px;
        pointer-events: none;
        z-index: 0;
    }
    

    
    /* Professional header */
    .main-header {
        font-size: 3rem;
        font-weight: 700;
        background: linear-gradient(135deg, #2563eb 0%, #3b82f6 50%, #60a5fa 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
        letter-spacing: -1px;
        text-align: center;
    }
    
    .creator-badge {
        font-size: 1rem;
        color: #4b5563;
        font-weight: 500;
        margin-top: -0.5rem;
        margin-bottom: 0.5rem;
        text-align: center;
    }
    
    .version-info {
        text-align: center;
        font-size: 0.875rem;
        color: #6b7280;
        margin-top: 0;
        margin-bottom: 2rem;
    }
    
    .version-badge {
        display: inline-block;
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
        color: white;
        padding: 4px 12px;
        border-radius: 6px;
        font-size: 0.75rem;
        font-weight: 600;
        margin: 0 8px;
        box-shadow: 0 2px 4px rgba(59, 130, 246, 0.3);
    }
    
    /* Professional card design */
    .source-box {
        background: #ffffff;
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #e5e7eb;
        margin: 1rem 0;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
        position: relative;
        transition: all 0.2s ease;
        color: #1e293b;
    }
    
    .source-box * {
        color: #334155;
    }
    
    .source-box h1, .source-box h2, .source-box h3, .source-box h4 {
        color: #0f172a !important;
    }
    
    .source-box:hover {
        border-color: #3b82f6;
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.15);
        transform: translateY(-2px);
    }
    
    /* Clean memory entries */
    .memory-entry {
        background: #ffffff;
        padding: 1.2rem;
        border-radius: 8px;
        margin: 0.8rem 0;
        border: 1px solid #e5e7eb;
        border-left: 4px solid #3b82f6;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
        position: relative;
        transition: all 0.2s ease;
        color: #1e293b;
    }
    
    .memory-entry * {
        color: #334155;
    }
    
    .memory-entry:hover {
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
    }
    
    /* Modern button styling */
    .stButton>button {
        width: 100%;
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        font-size: 0.95rem;
        transition: all 0.2s ease;
        box-shadow: 0 2px 4px rgba(59, 130, 246, 0.3);
    }
    
    .stButton>button:hover {
        background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%);
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);
        transform: translateY(-1px);
    }
    
    .stButton>button:active {
        transform: translateY(0);
        box-shadow: 0 2px 4px rgba(59, 130, 246, 0.3);
    }
    
    /* Clean sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #ffffff 0%, #f9fafb 100%);
        border-right: 1px solid #d1d5db;
    }
    
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #111827 !important;
    }
    
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] div {
        color: #374151 !important;
    }
    
    [data-testid="stSidebar"] .stMarkdown {
        color: #1f2937 !important;
    }
    
    /* Modern tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        background: #ffffff;
        padding: 0.5rem;
        border-bottom: 2px solid #e5e7eb;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border: none;
        border-bottom: 2px solid transparent;
        color: #4b5563 !important;
        font-weight: 500;
        padding: 0.75rem 1.25rem;
        transition: all 0.2s ease;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        color: #2563eb !important;
        background: #f3f4f6;
        border-radius: 6px 6px 0 0;
    }
    
    .stTabs [aria-selected="true"] {
        background: transparent;
        border-bottom: 2px solid #3b82f6;
        color: #2563eb !important;
        font-weight: 600;
    }
    
    /* Clean input fields */
    .stTextInput>div>div>input, .stTextArea>div>div>textarea {
        background: #ffffff;
        border: 1px solid #d1d5db;
        border-radius: 8px;
        color: #0f172a !important;
        padding: 0.75rem;
        font-size: 1rem;
    }
    
    .stTextInput>div>div>input::placeholder,
    .stTextArea>div>div>textarea::placeholder {
        color: #9ca3af;
    }
    
    .stTextInput>div>div>input:focus, .stTextArea>div>div>textarea:focus {
        border: 2px solid #3b82f6;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
        background: #ffffff;
        color: #0f172a !important;
        outline: none;
    }
    
    /* Clean metric cards */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
        color: #0f172a !important;
    }
    
    [data-testid="stMetricLabel"] {
        color: #475569 !important;
    }
    
    [data-testid="stMetricDelta"] {
        color: #64748b !important;
    }
    
    /* Source type badges */
    .source-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 6px;
        font-size: 0.85rem;
        font-weight: 600;
        margin-right: 8px;
    }
    
    .badge-local {
        background: #d1fae5;
        border: 1px solid #10b981;
        color: #047857;
    }
    
    .badge-web {
        background: #dbeafe;
        border: 1px solid #3b82f6;
        color: #1e40af;
    }
    
    .badge-arxiv {
        background: #f3e8ff;
        border: 1px solid #a855f7;
        color: #7c3aed;
    }
    
    /* Error message styling */
    .stAlert {
        border-radius: 8px;
        border-left: 4px solid;
    }
    
    /* Progress indicators */
    .stProgress > div > div {
        background: linear-gradient(90deg, #3b82f6, #8b5cf6);
    }
    
    /* Code blocks */
    code {
        background: #f1f5f9;
        color: #0f172a !important;
        padding: 2px 6px;
        border-radius: 4px;
        font-size: 0.9em;
    }
    
    pre {
        background: #f1f5f9;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 1rem;
        color: #1e293b !important;
    }
    
    /* Streamlit text elements */
    .stMarkdown, .stText {
        color: #334155 !important;
    }
    
    /* Success/Info/Warning boxes */
    .stSuccess, .stInfo, .stWarning, .stError {
        color: #1e293b !important;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        color: #1f2937 !important;
    }
    
    /* JSON display */
    .stJson {
        background: #f8fafc;
        color: #0f172a !important;
    }
    
    /* Answer card styling */
    .answer-card {
        background: linear-gradient(135deg, #ffffff 0%, #f0f9ff 100%);
        padding: 2rem;
        border-radius: 16px;
        border: 2px solid #3b82f6;
        margin: 1.5rem 0;
        box-shadow: 0 8px 24px rgba(59, 130, 246, 0.15);
        position: relative;
    }
    
    .answer-card::before {
        content: '💡';
        position: absolute;
        top: -15px;
        left: 20px;
        font-size: 2rem;
        background: white;
        padding: 0 10px;
    }
    
    .answer-header {
        font-size: 1.5rem;
        font-weight: 700;
        color: #1e40af;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .answer-content {
        font-size: 1.05rem;
        line-height: 1.8;
        color: #1e293b;
    }
    
    .answer-content p {
        margin-bottom: 1rem;
    }
    
    .answer-content strong {
        color: #0f172a;
        font-weight: 600;
    }
    
    .answer-content code {
        background: #e0f2fe;
        color: #0c4a6e;
        padding: 2px 6px;
        border-radius: 4px;
    }
    
    /* Clean scrollbar */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: #f3f4f6;
        border-radius: 5px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #9ca3af;
        border-radius: 5px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #6b7280;
    }
</style>
""", unsafe_allow_html=True)
else:
    # Dark Cyberpunk Theme (Original)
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
    
    /* Enhanced metric cards */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
        color: #00ffff;
        text-shadow: 0 0 10px rgba(0, 255, 255, 0.6);
    }
    
    /* Source type badges */
    .source-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 12px;
        font-size: 0.85rem;
        font-weight: 600;
        margin-right: 8px;
    }
    
    .badge-local {
        background: rgba(0, 255, 136, 0.2);
        border: 1px solid #00ff88;
        color: #00ff88;
    }
    
    .badge-web {
        background: rgba(0, 255, 255, 0.2);
        border: 1px solid #00ffff;
        color: #00ffff;
    }
    
    .badge-arxiv {
        background: rgba(255, 0, 255, 0.2);
        border: 1px solid #ff00ff;
        color: #ff00ff;
    }
    
    /* Error message styling */
    .stAlert {
        border-radius: 0;
        border-left: 4px solid;
    }
    
    /* Progress indicators */
    .stProgress > div > div {
        background: linear-gradient(90deg, #00ffff, #ff00ff);
    }
    
    /* Answer card styling */
    .answer-card {
        background: linear-gradient(135deg, rgba(0, 255, 255, 0.08) 0%, rgba(0, 255, 136, 0.08) 100%);
        padding: 2rem;
        border-radius: 0;
        border: 2px solid;
        border-image: linear-gradient(135deg, #00ffff, #00ff88) 1;
        margin: 1.5rem 0;
        box-shadow: 
            0 0 30px rgba(0, 255, 255, 0.3),
            inset 0 0 30px rgba(0, 255, 255, 0.05);
        position: relative;
        backdrop-filter: blur(10px);
    }
    
    .answer-card::before {
        content: '◆';
        position: absolute;
        top: -15px;
        left: 20px;
        font-size: 2rem;
        color: #00ffff;
        background: #000;
        padding: 0 10px;
        text-shadow: 0 0 20px rgba(0, 255, 255, 0.8);
    }
    
    .answer-header {
        font-size: 1.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #00ffff 0%, #00ff88 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
        text-transform: uppercase;
        letter-spacing: 2px;
    }
    
    .answer-content {
        font-size: 1.05rem;
        line-height: 1.8;
        color: #00ff88;
    }
    
    .answer-content p {
        margin-bottom: 1rem;
        color: #00ff88;
    }
    
    .answer-content strong {
        color: #00ffff;
        font-weight: 600;
        text-shadow: 0 0 5px rgba(0, 255, 255, 0.5);
    }
    
    .answer-content code {
        background: rgba(0, 255, 255, 0.1);
        color: #00ffff;
        padding: 2px 6px;
        border: 1px solid rgba(0, 255, 255, 0.3);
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
    
    # Theme Toggle
    st.markdown("### 🎨 Theme")
    theme_col1, theme_col2 = st.columns(2)
    
    with theme_col1:
        if st.button("☀️ Light", use_container_width=True, type="primary" if st.session_state.theme == 'light' else "secondary"):
            st.session_state.theme = 'light'
            st.rerun()
    
    with theme_col2:
        if st.button("🌙 Dark", use_container_width=True, type="primary" if st.session_state.theme == 'dark' else "secondary"):
            st.session_state.theme = 'dark'
            st.rerun()
    
    st.markdown("---")
    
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
                    json={"docs_dir": "data/docs"},
                    timeout=180
                )
                if response.status_code == 200:
                    result = response.json()
                    st.success("✅ Index rebuilt successfully!")
                    with st.expander("📊 Rebuild Details"):
                        st.json(result)
                    logger.info("Index rebuild completed successfully")
                else:
                    st.error(f"❌ Error: {response.text}")
                    logger.error(f"Index rebuild failed with status {response.status_code}: {response.text}")
            except requests.exceptions.Timeout:
                st.error("⏱️ Rebuild timed out after 3 minutes")
                st.info("💡 This is normal for large document collections. Check the API terminal for progress.")
                logger.warning("Index rebuild timeout")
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
        # Use a unique key based on file name and size to detect new uploads
        file_key = f"{uploaded_file.name}_{uploaded_file.size}"
        
        # Only process if this is a new file upload
        if 'last_uploaded_file' not in st.session_state or st.session_state.last_uploaded_file != file_key:
            try:
                logger.info(f"Uploading file: {uploaded_file.name}")
                docs_dir = Path("data/docs")
                docs_dir.mkdir(parents=True, exist_ok=True)
                
                file_path = docs_dir / uploaded_file.name
                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
                st.success(f"✅ Uploaded: {uploaded_file.name}")
                st.info("💡 Click 'Rebuild Index' to include this file in search")
                st.info("🔄 File now visible in Sources tab - switch to Sources tab to see it")
                logger.info(f"File uploaded successfully: {file_path}")
                
                # Mark this file as processed
                st.session_state.last_uploaded_file = file_key
                st.session_state.last_sources_count = 0  # Reset to trigger Sources tab refresh
                
            except Exception as e:
                st.error(f"❌ Upload failed: {e}")
                logger.error(f"File upload error: {type(e).__name__} - {str(e)}", exc_info=True)
    
    st.markdown("---")
    
    # Configuration
    st.markdown("### 🎛️ Query Settings")
    user_id = st.text_input("User ID", value="harish", help="Your user identifier for memory")
    top_k = st.slider("Max Sources", 3, 12, 6, help="Number of sources to retrieve")
    
    # Advanced settings
    with st.expander("⚙️ Advanced Settings"):
        query_timeout = st.slider("Query Timeout (seconds)", 30, 300, 120, step=30, 
                                 help="Maximum time to wait for query results. Increase if using LLM synthesis or web scraping.")
        st.caption("💡 Recommended: 60s for text-only, 120s with LLM, 180s+ with web scraping")
    
    st.markdown("---")
    
    # Query History
    if st.session_state.query_history:
        st.markdown("### 📜 Recent Queries")
        for idx, q in enumerate(reversed(st.session_state.query_history[-5:]), 1):
            if st.button(f"🔍 {q[:40]}...", key=f"hist_{idx}", use_container_width=True):
                st.session_state.selected_query = q
    
    st.markdown("---")
    
    # Info
    st.markdown("### ℹ️ About")
    st.markdown("""
    **Context Engineering Assistant**
    
    Multi-source RAG system with:
    - 📚 Document search (FAISS)
    - 🌐 Web scraping
    - 📄 arXiv papers
    - 🧠 Memory system
    """)

# Main content
st.markdown('<h1 class="main-header">🧠 Context Engineering Assistant</h1>', unsafe_allow_html=True)
st.markdown(f'<p class="creator-badge">Built by <strong>Harish Kumar</strong> | {BUILD_DATE}</p>', unsafe_allow_html=True)
st.markdown(f'<p class="version-info"><span class="version-badge">v{VERSION}</span></p>', unsafe_allow_html=True)

# Create tabs
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(["💬 Chat", "📚 Sources", "🧠 Memory", "📊 Stats", "🔍 Search Path", "📈 Analytics"])

with tab1:
    st.markdown("### Ask a Question")
    
    # Query input
    col1, col2 = st.columns([5, 1])
    with col1:
        # Check if query selected from history
        default_query = st.session_state.get('selected_query', '')
        query = st.text_input(
            "Your question:",
            value=default_query,
            placeholder="e.g., What are best practices for RAG systems?",
            label_visibility="collapsed"
        )
        # Clear selected query after use
        if 'selected_query' in st.session_state:
            del st.session_state.selected_query
    with col2:
        submit = st.button("🚀 Submit", use_container_width=True, type="primary")
    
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
        # Validate query
        if len(query.strip()) < 3:
            st.warning("⚠️ Query too short. Please enter at least 3 characters.")
        elif len(query) > 500:
            st.warning("⚠️ Query too long. Please keep it under 500 characters.")
        else:
            # Add to history
            if query not in st.session_state.query_history:
                st.session_state.query_history.append(query)
            
            # Progress tracking
            start_time = time.time()
            api_start = None
            search_start = None
            synthesis_start = None
            
            with st.status("🔍 Processing your query...", expanded=True) as status:
                try:
                    st.write("📡 Connecting to API...")
                    logger.info(f"Processing query: {query[:100]}... (user: {user_id})")
                    api_start = time.time()
                    
                    st.write("🔍 Searching vector database...")
                    search_start = time.time()
                    response = requests.get(
                        f"{API_URL}/ask",
                        params={"q": query, "user": user_id},
                        timeout=query_timeout
                    )
                    
                    if response.status_code == 200:
                        st.write("🤖 Synthesizing answer...")
                        synthesis_start = time.time()
                        data = response.json()
                        
                        # Track performance
                        query_time = time.time() - start_time
                        api_time = time.time() - api_start
                        search_time = synthesis_start - search_start if synthesis_start else 0
                        synthesis_time = time.time() - synthesis_start if synthesis_start else 0
                        
                        st.session_state.last_query_time = query_time
                        st.session_state.last_sources_count = len(data.get('sources', []))
                        
                        # Store detailed analytics
                        analytics_entry = {
                            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
                            'query': query,
                            'total_time': query_time,
                            'api_time': api_time,
                            'search_time': search_time,
                            'synthesis_time': synthesis_time,
                            'sources_count': len(data.get('sources', [])),
                            'sources': data.get('sources', []),
                            'answer_length': len(data.get('answer', '')),
                            'status': 'success',
                            'user_id': user_id
                        }
                        st.session_state.analytics_data.append(analytics_entry)
                        # Keep only last 50 queries
                        if len(st.session_state.analytics_data) > 50:
                            st.session_state.analytics_data = st.session_state.analytics_data[-50:]
                        
                        logger.info(f"Query successful. Retrieved {len(data.get('sources', []))} sources in {query_time:.2f}s")
                        status.update(label="✅ Complete!", state="complete")
                        
                        # Display answer with enhanced card
                        answer_text = data.get("answer", "No answer returned.")
                        
                        st.markdown(f"""
                        <div class="answer-card">
                            <div class="answer-header">✨ Answer</div>
                            <div class="answer-content">
                                {answer_text}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Copy button and performance info
                        col1, col2, col3 = st.columns([2, 1, 1])
                        with col1:
                            if st.button("📋 Copy Answer", key="copy_answer"):
                                st.code(answer_text, language=None)
                                st.success("✅ Answer ready to copy!")
                        with col2:
                            st.caption(f"⚡ {query_time:.2f}s")
                        with col3:
                            st.caption(f"📊 {len(data.get('sources', []))} sources")
                        
                        # Display sources with enhanced cards
                        st.markdown("### 📚 Retrieved Sources")
                        sources = data.get("sources", [])
                        
                        if sources:
                            for idx, src in enumerate(sources[:top_k], 1):
                                source_name = src.get('source', 'Unknown')
                                score = src.get('score', 0)
                                text = src.get('text', 'N/A')
                                
                                # Determine source type
                                if 'web:' in source_name:
                                    badge_class = 'badge-web'
                                    badge_icon = '🌐'
                                    badge_label = 'WEB'
                                elif 'arxiv' in source_name.lower():
                                    badge_class = 'badge-arxiv'
                                    badge_icon = '📄'
                                    badge_label = 'ARXIV'
                                else:
                                    badge_class = 'badge-local'
                                    badge_icon = '📚'
                                    badge_label = 'LOCAL'
                                
                                st.markdown(f"""
                                <div class="source-box">
                                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                                        <div>
                                            <span class="source-badge {badge_class}">{badge_icon} {badge_label}</span>
                                            <strong style="color: #00ffff;">Source {idx}</strong>
                                        </div>
                                        <span style="color: #ff00ff; font-weight: 600;">Score: {score:.3f}</span>
                                    </div>
                                    <p style="color: #00ff88; margin: 0.5rem 0;"><strong>From:</strong> {source_name}</p>
                                </div>
                                """, unsafe_allow_html=True)
                                
                                with st.expander("📖 View Content"):
                                    st.markdown(text)
                        else:
                            st.info("No sources retrieved. Try rebuilding the index.")
                            logger.warning("No sources retrieved for query")
                        
                    else:
                        status.update(label="❌ Failed", state="error")
                        st.error(f"❌ API Error: {response.status_code}")
                        
                        with st.expander("🔍 Error Details"):
                            st.code(response.text)
                        
                        with st.expander("🛠️ Troubleshooting"):
                            st.markdown("""
                            **Possible solutions:**
                            1. Check if the API is running
                            2. Verify the query format
                            3. Check the server logs
                            4. Try rebuilding the index
                            """)
                        
                        logger.error(f"Query failed with status {response.status_code}: {response.text}")
                        
                except requests.exceptions.ConnectionError as e:
                    status.update(label="❌ Connection Failed", state="error")
                    st.error("🔌 **Cannot connect to API**")
                    
                    with st.expander("🛠️ Troubleshooting Steps"):
                        st.markdown("""
                        **1. Check if FastAPI is running:**
                        ```bash
                        uvicorn app.app:app --reload --port 8000
                        ```
                        
                        **2. Or use the startup script:**
                        ```bash
                        .\start_all.ps1
                        ```
                        
                        **3. Verify the API URL:**
                        - Current: `http://localhost:8000`
                        - Check if port 8000 is available
                        
                        **4. Check firewall settings**
                        """)
                        
                        if st.button("🔄 Retry Connection"):
                            st.rerun()
                    
                    logger.error(f"API connection error during query: {str(e)}")
                
                except requests.exceptions.Timeout:
                    status.update(label="⏱️ Timeout", state="error")
                    st.error(f"⏱️ **Query timed out after {query_timeout}s**")
                    
                    with st.expander("🛠️ Solutions to Fix Timeout"):
                        st.markdown(f"""
                        Your query exceeded the {query_timeout}s timeout limit. Try these solutions:
                        
                        **Quick Fixes:**
                        1. **Increase timeout** in sidebar → Advanced Settings (current: {query_timeout}s)
                           - Recommend: 180s for slow queries
                           - Recommend: 300s if using web scraping
                        
                        2. **Disable slow features** in `.env` file:
                           ```bash
                           DISABLE_LLM_SYNTHESIS=true      # Skip LLM (saves 60-90s)
                           ENABLE_WEB_FALLBACK=false       # Skip web search (saves 10-20s)
                           ```
                        
                        **Performance Optimization:**
                        - If using Ollama: Install on GPU (5-10s vs 60-90s on CPU)
                        - If using OpenAI: Ensure API key is valid and service is reachable
                        - Rebuild index if it's corrupted: Click "🔄 Rebuild Index" in sidebar
                        
                        **Current Configuration:**
                        - Timeout: {query_timeout}s
                        - Sources: {top_k}
                        - User: {user_id}
                        """)
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            if st.button("🔄 Retry with Same Settings"):
                                st.rerun()
                        with col2:
                            if st.button("⚡ Retry with Fast Mode (Text-only)"):
                                st.info("💡 Set DISABLE_LLM_SYNTHESIS=true in .env and restart the API")
                    
                    logger.error(f"Query timeout after {query_timeout}s for query: {query[:100]}")
                
                except Exception as e:
                    status.update(label="❌ Error", state="error")
                    st.error(f"❌ **Unexpected Error:** {type(e).__name__}")
                    
                    with st.expander("📋 Error Details"):
                        st.code(str(e))
                    
                    logger.error(f"Query exception: {type(e).__name__} - {str(e)}", exc_info=True)

with tab2:
    st.markdown("### 📚 All Indexed Sources")
    
    # Add refresh button
    col1, col2 = st.columns([4, 1])
    with col1:
        st.caption("Documents in `data/docs/` directory")
    with col2:
        if st.button("🔄 Refresh", key="refresh_sources"):
            st.rerun()
    
    docs_dir = Path("data/docs")
    if docs_dir.exists():
        # Get both .md and .txt files
        md_files = sorted(docs_dir.glob("*.md"))
        txt_files = sorted(docs_dir.glob("*.txt"))
        all_files = list(md_files) + list(txt_files)
        
        if all_files:
            st.info(f"📊 Found {len(all_files)} document(s): {len(md_files)} markdown, {len(txt_files)} text")
            
            # Sort by modification time (newest first)
            all_files_sorted = sorted(all_files, key=lambda f: f.stat().st_mtime, reverse=True)
            
            for file in all_files_sorted:
                # Determine file type icon
                icon = "📝" if file.suffix == ".md" else "📄"
                
                # Get file metadata
                file_size = file.stat().st_size
                mod_time = datetime.fromtimestamp(file.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
                
                with st.expander(f"{icon} {file.name} ({file_size:,} bytes)"):
                    try:
                        content = file.read_text(encoding='utf-8')
                        
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Characters", f"{len(content):,}")
                        with col2:
                            st.metric("Lines", len(content.splitlines()))
                        with col3:
                            st.metric("Words", len(content.split()))
                        
                        st.caption(f"📅 Last modified: {mod_time}")
                        
                        st.markdown("**Preview:**")
                        preview_length = 500
                        if len(content) > preview_length:
                            st.code(content[:preview_length] + "...\n\n[Truncated - Full content available after indexing]")
                        else:
                            st.code(content)
                        
                        # Add delete button
                        if st.button(f"🗑️ Delete {file.name}", key=f"del_{file.name}"):
                            try:
                                file.unlink()
                                st.success(f"✅ Deleted {file.name}")
                                logger.info(f"Deleted file: {file.name}")
                                time.sleep(0.3)
                                st.rerun()
                            except Exception as e:
                                st.error(f"Failed to delete: {e}")
                                
                    except Exception as e:
                        st.error(f"Error reading file: {e}")
        else:
            st.warning("📭 No documents found in data/docs/")
            st.info("💡 Upload files using the sidebar uploader")
    else:
        st.warning("📁 Documents directory not found")
        if st.button("Create Directory"):
            docs_dir.mkdir(parents=True, exist_ok=True)
            st.success("✅ Created data/docs/ directory")
            st.rerun()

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
    
    # Real-time FAISS metrics
    try:
        from vector.faiss_store import get_index_stats
        stats = get_index_stats()
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("🗂️ Total Vectors", stats['total_vectors'])
        
        with col2:
            st.metric("📝 Permanent", stats['permanent_chunks'])
        
        with col3:
            st.metric("⏰ Temporary", stats['temporary_chunks'])
        
        with col4:
            st.metric("📁 Sources", len(stats['sources']))
    except Exception as e:
        logger.error(f"Failed to get FAISS stats: {e}")
        st.error("⚠️ Could not retrieve FAISS statistics")
    
    st.markdown("---")
    
    # Performance metrics
    st.markdown("### ⚡ Performance Metrics")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        docs_dir = Path("data/docs")
        doc_count = len(list(docs_dir.glob("*.md"))) + len(list(docs_dir.glob("*.txt"))) if docs_dir.exists() else 0
        st.metric("📄 Document Files", doc_count)
    
    with col2:
        if st.session_state.last_query_time:
            st.metric("⏱️ Last Query Time", f"{st.session_state.last_query_time:.2f}s")
        else:
            st.metric("⏱️ Last Query Time", "N/A")
    
    with col3:
        memory_file = Path("memory.jsonl")
        if memory_file.exists():
            with open(memory_file, 'r') as f:
                memory_count = sum(1 for line in f if line.strip())
        else:
            memory_count = 0
        st.metric("💬 Total Queries", memory_count)
    
    # FAISS Index Details
    if stats and stats['sources']:
        st.markdown("### 📊 Index Breakdown")
        
        # Create a simple bar chart of sources
        import pandas as pd
        source_df = pd.DataFrame([
            {"Source": k, "Chunks": v} 
            for k, v in sorted(stats['sources'].items(), key=lambda x: x[1], reverse=True)[:10]
        ])
        
        if not source_df.empty:
            st.bar_chart(source_df.set_index("Source"))
    
    st.markdown("---")
    
    # System info
    st.markdown("### 🛠️ System Information")
    
    info_col1, info_col2 = st.columns(2)
    
    with info_col1:
        st.markdown("**📦 Core Dependencies:**")
        st.code("""
✓ FAISS (Vector DB)
✓ SentenceTransformers (Embeddings)
✓ FastAPI (Backend API)
✓ Streamlit (UI)
        """)
        
        st.markdown("**🔧 Optional Features:**")
        st.code("""
○ Ollama (Local LLM)
○ OpenAI (Cloud LLM)
○ Firecrawl (Web Scraping)
○ Zep (Memory Store)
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

with tab5:
    st.markdown("### 🔍 Search Path & Architecture")
    
    st.markdown("""
    This tab shows how your query flows through the system to generate an answer.
    """)
    
    # Visual workflow
    st.markdown("### 📊 Query Processing Workflow")
    
    st.markdown("""
    ```
    ┌─────────────────────────────────────────────────────────────────┐
    │                     USER QUERY INPUT                             │
    └──────────────────────┬──────────────────────────────────────────┘
                           │
                           ▼
    ┌─────────────────────────────────────────────────────────────────┐
    │  STEP 1: Query Embedding (SentenceTransformer)                  │
    │  • Model: all-MiniLM-L6-v2                                      │
    │  • Dimension: 384                                               │
    │  • Normalization: L2                                            │
    └──────────────────────┬──────────────────────────────────────────┘
                           │
                           ▼
    ┌─────────────────────────────────────────────────────────────────┐
    │  STEP 2: Vector Search (FAISS IndexFlatIP)                     │
    │  • Search: Top-K similar vectors                                │
    │  • Threshold: 0.75 (configurable)                              │
    │  • Filter: Exclude temporary content (optional)                │
    └──────────────────────┬──────────────────────────────────────────┘
                           │
                           ▼
    ┌─────────────────────────────────────────────────────────────────┐
    │  STEP 3: Fallback Strategy (if needed)                         │
    │  • Trigger: score < 0.75 OR < 3 results                        │
    │  • Academic Query → arXiv search                               │
    │  • General Query → Web scraping                                │
    └──────────────────────┬──────────────────────────────────────────┘
                           │
                           ▼
    ┌─────────────────────────────────────────────────────────────────┐
    │  STEP 4: Context Filtering                                      │
    │  • Remove duplicates                                            │
    │  • Prioritize local (+0.15 bonus)                              │
    │  • Cap web/arxiv scores                                         │
    │  • Keep top 6 sources                                           │
    └──────────────────────┬──────────────────────────────────────────┘
                           │
                           ▼
    ┌─────────────────────────────────────────────────────────────────┐
    │  STEP 5: Answer Synthesis                                       │
    │  Priority 1: OpenAI GPT (if API key set)                       │
    │  Priority 2: Ollama (if running locally)                       │
    │  Priority 3: Text-based synthesis (always available)           │
    └──────────────────────┬──────────────────────────────────────────┘
                           │
                           ▼
    ┌─────────────────────────────────────────────────────────────────┐
    │  STEP 6: Memory Storage                                         │
    │  • Store Q&A pair in memory.jsonl                              │
    │  • Tag with user ID                                            │
    │  • Available for conversation history                          │
    └──────────────────────┬──────────────────────────────────────────┘
                           │
                           ▼
    ┌─────────────────────────────────────────────────────────────────┐
    │                    ANSWER RETURNED                              │
    └─────────────────────────────────────────────────────────────────┘
    ```
    """)
    
    st.markdown("---")
    
    # Component details
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🗂️ Vector Storage")
        st.markdown("""
        **FAISS (Facebook AI Similarity Search)**
        - Type: IndexFlatIP (Inner Product)
        - Similarity: Cosine (via L2 normalization)
        - Storage: Local disk (`./faiss_db/`)
        - Metadata: Stored separately (pickle)
        
        **Features:**
        - ✅ Fast similarity search
        - ✅ No external dependencies
        - ✅ Metadata filtering (temporary/permanent)
        - ✅ TTL-based cleanup
        """)
        
        st.markdown("### 🎯 Scoring Strategy")
        st.markdown("""
        **Local Documents:**
        - Raw similarity score from FAISS
        - +0.15 bonus in filtering stage
        
        **Web Results:**
        - Capped at `min(0.40, max_local - 0.05)`
        - Ensures local always ranks higher
        
        **arXiv Papers:**
        - Capped at `min(0.45, max_local - 0.05)`
        - Slightly higher than web
        """)
    
    with col2:
        st.markdown("### 🧠 LLM Synthesis")
        st.markdown("""
        **Fallback Chain:**
        1. **OpenAI GPT** (if `OPENAI_API_KEY` set)
           - Fast: 2-5 seconds
           - High quality
           - Costs per query
        
        2. **Ollama** (if running locally)
           - Medium: 60-90 seconds (CPU)
           - Good quality
           - Free, private
        
        3. **Text-based** (always available)
           - Very fast: <1 second
           - Basic quality
           - No dependencies
        
        **Toggle:** Set `DISABLE_LLM_SYNTHESIS=true` to skip to text-based
        """)
        
        st.markdown("### 🌐 Web Fallback")
        st.markdown("""
        **When triggered:**
        - Less than 3 local results
        - OR max score < 0.75
        - AND `ENABLE_WEB_FALLBACK=true`
        
        **Academic queries → arXiv:**
        - Keywords: ML, AI, research, paper, etc.
        - Fetches top 5 papers
        - Auto-indexed temporarily
        
        **General queries → Web scraping:**
        - Uses Jina AI (free tier)
        - Falls back to BeautifulSoup
        - Returns top 3 results
        """)
    
    st.markdown("---")
    
    st.markdown("### ⚙️ Configuration Options")
    
    config_col1, config_col2 = st.columns(2)
    
    with config_col1:
        st.markdown("""
        **Environment Variables (.env):**
        ```bash
        # Vector Search
        FAISS_INDEX_DIR=./faiss_db
        EMBED_MODEL=all-MiniLM-L6-v2
        
        # LLM Synthesis
        DISABLE_LLM_SYNTHESIS=false
        OLLAMA_MODEL=llama3.2
        OLLAMA_BASE_URL=http://localhost:11434
        OPENAI_API_KEY=sk-...
        
        # Web Fallback
        ENABLE_WEB_FALLBACK=true
        ARXIV_AUTO_INDEX_TTL=7
        
        # Memory
        ZEP_API_URL=https://...
        ZEP_API_KEY=...
        ```
        """)
    
    with config_col2:
        st.markdown("""
        **Query Parameters:**
        - `user`: User ID for memory (default: "harish")
        - `top_k`: Max sources to return (default: 6)
        - `enable_realtime_arxiv`: Enable arXiv fallback (default: true)
        - `include_temporary`: Include auto-indexed content (default: false)
        
        **Thresholds:**
        - Similarity threshold: 0.75
        - Min results for fallback: 3
        - Web score cap: 0.40
        - arXiv score cap: 0.45
        - Local bonus: +0.15
        """)

with tab6:
    st.markdown("### 📈 Query Analytics & Performance")
    
    # Cache statistics section
    st.markdown("### 💾 Query Cache Statistics")
    
    try:
        # Import cache module and get stats
        from cache import get_query_cache
        cache = get_query_cache()
        cache_stats = cache.get_stats()
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Cache Size", f"{cache_stats['size']}/{cache_stats['max_size']}")
        with col2:
            st.metric("TTL", f"{cache_stats['ttl_seconds']}s")
        with col3:
            st.metric("Total Accesses", cache_stats['total_accesses'])
        with col4:
            st.metric("Avg Accesses", f"{cache_stats['avg_accesses']:.1f}")
        
        # Cache details
        if cache.cache:
            with st.expander("📋 Cache Details", expanded=False):
                import pandas as pd
                cache_df = pd.DataFrame([
                    {
                        'Hash': hash_key[:12] + '...',
                        'Age (s)': f"{time.time() - timestamp:.1f}",
                        'Accesses': access_count,
                        'TTL Remaining': f"{max(0, cache_stats['ttl_seconds'] - (time.time() - timestamp)):.0f}s"
                    }
                    for hash_key, (_, timestamp, access_count) in cache.cache.items()
                ])
                st.dataframe(cache_df, use_container_width=True, hide_index=True)
                
                if st.button("🗑️ Clear Cache"):
                    cache.clear()
                    st.success("Cache cleared successfully!")
                    st.rerun()
    
    except Exception as e:
        st.warning(f"⚠️ Cache statistics unavailable: {e}")
    
    st.markdown("---")
    
    if not st.session_state.analytics_data:
        st.info("🔍 No analytics data yet. Run some queries to see detailed performance metrics!")
    else:
        # Summary metrics
        st.markdown("### 📊 Session Summary")
        
        total_queries = len(st.session_state.analytics_data)
        avg_time = sum(d['total_time'] for d in st.session_state.analytics_data) / total_queries
        total_sources = sum(d['sources_count'] for d in st.session_state.analytics_data)
        avg_sources = total_sources / total_queries
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Queries", total_queries)
        with col2:
            st.metric("Avg Response Time", f"{avg_time:.2f}s")
        with col3:
            st.metric("Total Sources", total_sources)
        with col4:
            st.metric("Avg Sources/Query", f"{avg_sources:.1f}")
        
        st.markdown("---")
        
        # Recent queries table
        st.markdown("### 🕐 Recent Queries")
        
        # Create DataFrame
        import pandas as pd
        df = pd.DataFrame([
            {
                'Timestamp': d['timestamp'],
                'Query': d['query'][:50] + '...' if len(d['query']) > 50 else d['query'],
                'Total Time (s)': f"{d['total_time']:.2f}",
                'API Time (s)': f"{d['api_time']:.2f}",
                'Search Time (s)': f"{d['search_time']:.2f}",
                'Synthesis (s)': f"{d['synthesis_time']:.2f}",
                'Sources': d['sources_count'],
                'Status': d['status']
            }
            for d in reversed(st.session_state.analytics_data[-10:])  # Last 10
        ])
        
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        st.markdown("---")
        
        # Detailed breakdown for selected query
        st.markdown("### 🔍 Query Detail Analysis")
        
        query_options = [f"{d['timestamp']} - {d['query'][:40]}..." for d in reversed(st.session_state.analytics_data)]
        selected_idx = st.selectbox(
            "Select a query to analyze:",
            range(len(query_options)),
            format_func=lambda x: query_options[x]
        )
        
        if selected_idx is not None:
            selected_data = st.session_state.analytics_data[-(selected_idx + 1)]
            
            # Query info
            col1, col2 = st.columns([2, 1])
            with col1:
                st.markdown(f"**Query:** {selected_data['query']}")
            with col2:
                st.markdown(f"**Timestamp:** {selected_data['timestamp']}")
            
            # Timing breakdown
            st.markdown("#### ⏱️ Timing Breakdown")
            
            timing_cols = st.columns(4)
            with timing_cols[0]:
                st.metric("Total Time", f"{selected_data['total_time']:.3f}s")
            with timing_cols[1]:
                st.metric("API Call", f"{selected_data['api_time']:.3f}s")
            with timing_cols[2]:
                st.metric("Vector Search", f"{selected_data['search_time']:.3f}s")
            with timing_cols[3]:
                st.metric("Synthesis", f"{selected_data['synthesis_time']:.3f}s")
            
            # Timing visualization
            st.markdown("#### 📊 Time Distribution")
            
            timing_data = pd.DataFrame({
                'Stage': ['API Call', 'Vector Search', 'Synthesis'],
                'Time (s)': [
                    selected_data['api_time'],
                    selected_data['search_time'],
                    selected_data['synthesis_time']
                ]
            })
            
            st.bar_chart(timing_data.set_index('Stage'))
            
            # Sources breakdown
            st.markdown("#### 📚 Sources Retrieved")
            
            st.markdown(f"**Total Sources:** {selected_data['sources_count']}")
            
            if selected_data['sources']:
                # Group by source type
                local_count = sum(1 for s in selected_data['sources'] if not ('web:' in s.get('source', '') or 'arxiv' in s.get('source', '').lower()))
                web_count = sum(1 for s in selected_data['sources'] if 'web:' in s.get('source', ''))
                arxiv_count = sum(1 for s in selected_data['sources'] if 'arxiv' in s.get('source', '').lower())
                
                source_cols = st.columns(3)
                with source_cols[0]:
                    st.metric("📚 Local Docs", local_count)
                with source_cols[1]:
                    st.metric("🌐 Web", web_count)
                with source_cols[2]:
                    st.metric("📄 arXiv", arxiv_count)
                
                # Score distribution
                st.markdown("#### 🎯 Source Scores")
                
                score_data = pd.DataFrame([
                    {
                        'Source': s.get('source', 'Unknown')[:30] + '...' if len(s.get('source', '')) > 30 else s.get('source', 'Unknown'),
                        'Score': s.get('score', 0)
                    }
                    for s in selected_data['sources'][:10]  # Top 10
                ])
                
                st.bar_chart(score_data.set_index('Source'))
                
                # Detailed source table
                with st.expander("📋 View All Sources"):
                    source_df = pd.DataFrame([
                        {
                            'Source': s.get('source', 'Unknown'),
                            'Score': f"{s.get('score', 0):.3f}",
                            'Text Preview': s.get('text', '')[:100] + '...'
                        }
                        for s in selected_data['sources']
                    ])
                    st.dataframe(source_df, use_container_width=True, hide_index=True)
            
            # Answer metrics
            st.markdown("#### 💬 Answer Metrics")
            
            answer_cols = st.columns(3)
            with answer_cols[0]:
                st.metric("Answer Length", f"{selected_data['answer_length']} chars")
            with answer_cols[1]:
                words = selected_data['answer_length'] // 5  # Rough estimate
                st.metric("Est. Words", words)
            with answer_cols[2]:
                st.metric("User", selected_data['user_id'])
        
        st.markdown("---")
        
        # Performance trends
        st.markdown("### 📈 Performance Trends")
        
        if len(st.session_state.analytics_data) > 1:
            trend_data = pd.DataFrame([
                {
                    'Query #': i + 1,
                    'Total Time': d['total_time'],
                    'Sources': d['sources_count']
                }
                for i, d in enumerate(st.session_state.analytics_data)
            ])
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**Response Time Trend**")
                st.line_chart(trend_data.set_index('Query #')['Total Time'])
            with col2:
                st.markdown("**Sources Retrieved Trend**")
                st.line_chart(trend_data.set_index('Query #')['Sources'])
        
        # Clear analytics button
        st.markdown("---")
        if st.button("🗑️ Clear Analytics Data"):
            st.session_state.analytics_data = []
            st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>🧠 Context Engineering Assistant | Powered by FAISS, SentenceTransformers & FastAPI</p>
    <p>📚 <a href='https://www.dailydoseofds.com/p/building-a-context-engineering-workflow/' target='_blank'>Learn More</a></p>
</div>
""", unsafe_allow_html=True)

# Log session end
logger.info("Streamlit session rendered successfully")
