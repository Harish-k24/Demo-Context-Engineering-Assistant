# memory/zep_store.py
import os
import json
import httpx

ZEP = os.getenv("ZEP_API_URL")
KEY = os.getenv("ZEP_API_KEY")

def append(user: str, message: str, response: str):
    if ZEP and KEY:
        try:
            with httpx.Client(timeout=10) as c:
                c.post(
                    f"{ZEP}/api/v2/memory",
                    headers={"Authorization": f"Bearer {KEY}"},
                    json={"user_id": user, "message": message, "response": response}
                )
        except Exception as e:
            print(f"Error appending to Zep: {e}")
            _fallback_append(user, message, response)
    else:
        _fallback_append(user, message, response)

def _fallback_append(user: str, message: str, response: str):
    with open("memory.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"user": user, "message": message, "response": response}) + "\n")

def recent(user: str, k=5):
    if not os.path.exists("memory.jsonl"):
        return []
    
    rows = [
        json.loads(x)
        for x in open("memory.jsonl", encoding="utf-8").read().splitlines()
        if x
    ]
    return [r for r in rows if r.get("user") == user][-k:]
