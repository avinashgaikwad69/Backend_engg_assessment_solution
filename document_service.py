from app.db.mongo import doc_collection
from app.db.redis import r
from app.utils.hash import generate_hash
from datetime import datetime
import json

MAX_ACTIVE = 3

async def create_document(data):
    content_hash = generate_hash(data.content)

    cache_key = f"cache:{data.user_id}:{content_hash}"
    cached = r.get(cache_key)
    if cached:
        return json.loads(cached)

    active_key = f"user:{data.user_id}:active"
    active_jobs = int(r.get(active_key) or 0)

    if active_jobs >= MAX_ACTIVE:
        return {"error": "Rate limit exceeded"}

    doc = {
        "user_id": data.user_id,
        "title": data.title,
        "content": data.content,
        "content_hash": content_hash,
        "status": "queued",
        "summary": None,
        "created_at": datetime.utcnow()
    }

    result = await doc_collection.insert_one(doc)

    r.incr(active_key)
    r.lpush("queue", str(result.inserted_id))

    return {"id": str(result.inserted_id), "status": "queued"}