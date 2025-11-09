# Quick Fix: Start Milvus

## Problem
You're seeing "No answer returned" because **Milvus vector database is offline**.

The logs show:
```
Milvus connection failed: Fail connecting to server on 127.0.0.1:19530
Retrieved 0 sources
```

## Solution: Start Milvus

### Option 1: Using Docker Desktop (Recommended)

1. **Open Docker Desktop**
   - Make sure Docker Desktop is running

2. **Start Milvus**
   ```powershell
   cd D:\CODE\x-Project\context_engineering_demo_local
   docker-compose up -d
   ```

3. **Wait 30 seconds** for Milvus to initialize

4. **Verify it's running:**
   ```powershell
   docker ps
   ```
   You should see containers: milvus-standalone, milvus-minio, milvus-etcd

5. **Rebuild the index** in Streamlit UI (click [REBUILD] Rebuild Index)

6. **Try your query again**

### Option 2: Without Milvus (Limited)

If you can't run Docker/Milvus, the system now provides a helpful error message explaining:
- Why there's no answer
- How to start Milvus
- Where to find documents manually

## What Changed

I've updated the code to handle Milvus being offline:

### Before:
- Empty response when Milvus is down
- "No answer returned"
- Confusing for users

### After:
- Clear error message explaining the issue
- Instructions on how to fix it
- Graceful degradation

## Test After Starting Milvus

1. Start Milvus: `docker-compose up -d`
2. Rebuild index in UI
3. Try query: "What are the main types of machine learning?"
4. Should now get proper answer with sources!

## Verify Everything is Working

```powershell
# Check Milvus is running
docker ps | Select-String milvus

# Check FastAPI logs
# Should see: "Indexed X chunks"

# Check Streamlit UI
# Stats tab should show Milvus: [OK] Connected
```

## Troubleshooting

**Docker not installed?**
- Download from: https://www.docker.com/products/docker-desktop

**Port 19530 already in use?**
- Stop other Milvus instances
- Check docker-compose.yml port mappings

**Still getting errors?**
- Check `app_ui.log` for details
- Verify all services running: `docker-compose ps`
- Restart: `docker-compose restart`
