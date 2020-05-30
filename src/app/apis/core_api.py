from ..setting import APP_NAME, APP_DESCRIPTION, APP_VERSION
from fastapi import APIRouter

router = APIRouter()

@router.get("/")
async def root():
    return {"title": APP_NAME, "description": APP_DESCRIPTION}

@router.get("/health")
async def health():
    return {"title": APP_NAME, "description": APP_DESCRIPTION, "health": "100%"}