from fastapi import APIRouter

router = APIRouter()

@router.get("/")
async def root():
    return {"message": "Ready for your question paper"}