# [START] Quick Start Guide

## Single Command to Run Everything

```powershell
.\start_all.ps1
```

That's it! This single script will:

1. [OK] Check if Docker is installed
2. [OK] Start Milvus (3 containers)
3. [OK] Start FastAPI backend
4. [OK] Build vector index with all documents
5. [OK] Start Streamlit UI
6. [OK] Verify everything is working

## What You'll See

```
========================================
  CONTEXT ENGINEERING ASSISTANT
  Complete System Startup
========================================

[1/5] Checking Docker...
  [CHECK] Docker is installed

[2/5] Starting Milvus vector database...
  [CHECK] Milvus is healthy and ready

[3/5] Starting FastAPI backend...
  [CHECK] FastAPI is running on http://localhost:8000

[4/5] Building vector index...
  [CHECK] Index built successfully

[5/5] Starting Streamlit UI...
  [CHECK] Streamlit UI is running on http://localhost:8501

========================================
  [SUCCESS] SYSTEM IS READY!
========================================

[START] Next Steps:
  1. Open browser: http://localhost:8501
  2. Click example queries to test
  3. Check Stats tab to verify Milvus connection

[FEATURE] Monitoring services... (Press Ctrl+C to stop)
```

## When You're Done

**Press `Ctrl+C`** in the PowerShell window.

The script will automatically:
- Stop FastAPI
- Stop Streamlit
- (Optionally stop Milvus - edit script to enable)

## Requirements

- [OK] Docker Desktop installed and running
- [OK] Python 3.13+ with all dependencies installed
- [OK] PowerShell (comes with Windows)

## Troubleshooting

**"Docker is not installed"**
- Install Docker Desktop: https://www.docker.com/products/docker-desktop
- Make sure Docker Desktop is running

**"Port already in use"**
- Stop any existing services on ports 8000, 8501, or 19530
- Or restart your computer

**"Milvus not healthy"**
- Wait longer (it takes ~30 seconds to start)
- Check Docker Desktop app to see if containers are running
- Run: `docker-compose restart`

**Script exits immediately**
- Make sure you're in the project directory
- Run: `cd D:\CODE\x-Project\context_engineering_demo_local`
- Then: `.\start_all.ps1`

## Manual Commands (if script doesn't work)

If you prefer to start services manually:

```powershell
# Terminal 1: Start Milvus
docker-compose up -d

# Terminal 2: Start FastAPI
py -m uvicorn app.app:app --reload --port 8000

# Terminal 3: Start Streamlit
py -m streamlit run app_ui.py
```

Then build index:
```powershell
# In a new terminal
Invoke-WebRequest -Method POST -Uri "http://localhost:8000/index?docs_dir=data/docs"
```

## Logs

All UI logs are saved to: `app_ui.log`

View in real-time:
```powershell
Get-Content app_ui.log -Wait -Tail 50
```

## What's Running

After the script starts, you'll have:

- **3 Docker containers**: milvus-standalone, milvus-minio, milvus-etcd
- **1 FastAPI server**: Python process on port 8000
- **1 Streamlit app**: Python process on port 8501
- **Vector index**: 8 documents indexed in Milvus

All ready for testing! [SUCCESS]
