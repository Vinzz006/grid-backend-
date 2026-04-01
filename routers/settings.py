from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any
from .auth import get_current_user
from services import config

router = APIRouter(prefix="/api/settings", tags=["settings"])

@router.get("/")
async def get_settings(current_user: Dict = Depends(get_current_user)):
    return config.get_settings()

@router.post("/")
async def update_settings(settings: Dict[str, Any], current_user: Dict = Depends(get_current_user)):
    config.save_settings(settings)
    return {"status": "success", "message": "Settings updated", "data": settings}
