from fastapi import APIRouter, HTTPException
from bson import ObjectId
from app.services.db import db_worker

router = APIRouter()

@router.get("/")
async def get_all_candidates():
    cursor = db_worker.db["candidates"].find().sort("created_at", -1)
    candidates = await cursor.to_list(length=100)
    for c in candidates:
        c["_id"] = str(c["_id"])
    return candidates

@router.get("/{candidate_id}")
async def get_candidate_results(candidate_id: str):
    if not ObjectId.is_valid(candidate_id):
        raise HTTPException(status_code=400, detail="Invalid candidate ID format")
        
    candidate = await db_worker.db["candidates"].find_one({"_id": ObjectId(candidate_id)})
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
        
    candidate["_id"] = str(candidate["_id"])
    return candidate
