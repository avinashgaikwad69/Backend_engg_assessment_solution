from fastapi import FastAPI
from app.api.routes import router
from app.db.mongo import doc_collection

app = FastAPI()

app.include_router(router)

@app.on_event("startup")
async def startup():
    await doc_collection.create_index("user_id")
    await doc_collection.create_index("content_hash")

@app.get("/health")
async def health():
    return {"status": "ok"}