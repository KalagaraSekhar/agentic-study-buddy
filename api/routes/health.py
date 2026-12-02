
from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "application": "NVIDIA Agentic Study Buddy",
        "version": "1.0.0"
    }
