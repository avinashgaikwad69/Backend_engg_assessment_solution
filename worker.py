import time
import random
import asyncio
from bson import ObjectId
from app.db.mongo import doc_collection
from app.db.redis import r

def generate_summary(content):
    return content[:100] + "..."

async def process():
    while True:
        job = r.brpop("queue", timeout=5)
        if not job:
            continue

        doc_id = job[1]

        doc = await doc_collection.find_one({"_id": ObjectId(doc_id)})
        if not doc:
            continue

        await doc_collection.update_one(
            {"_id": ObjectId(doc_id)},
            {"$set": {"status": "processing"}}
        )

        await asyncio.sleep(random.randint(5, 10))

        if random.random() < 0.1:
            await doc_collection.update_one(
                {"_id": ObjectId(doc_id)},
                {"$set": {"status": "failed", "error": "Processing failed"}}
            )
        else:
            summary = generate_summary(doc["content"])

            await doc_collection.update_one(
                {"_id": ObjectId(doc_id)},
                {"$set": {"status": "completed", "summary": summary}}
            )

            cache_key = f"cache:{doc['user_id']}:{doc['content_hash']}"
            r.setex(cache_key, 3600, summary)

        r.decr(f"user:{doc['user_id']}:active")

if __name__ == "__main__":
    asyncio.run(process())