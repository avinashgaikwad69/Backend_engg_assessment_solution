from fastapi import APIRouter
from app.schemas.document import DocumentCreate
from app.services.document_service import create_document
from app.db.mongo import doc_collection
from bson import ObjectId

router = APIRouter()

@router.post("/documents")
async def create_doc(data: DocumentCreate):
    return await create_document(data)

@router.get("/documents/{doc_id}")
async def get_doc(doc_id: str):
    doc = await doc_collection.find_one({"_id": ObjectId(doc_id)})
    if not doc:
        return {"error": "Not found"}

    doc["_id"] = str(doc["_id"])
    return doc

@router.get("/users/{user_id}/documents")
async def list_docs(user_id: str):
    docs = []
    async for d in doc_collection.find({"user_id": user_id}):
        d["_id"] = str(d["_id"])
        docs.append(d)
    return docs