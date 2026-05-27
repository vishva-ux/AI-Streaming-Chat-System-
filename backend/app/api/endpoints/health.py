from fastapi import APIRouter

router = APIRouter()

@router.get("/health")
async def health_check():
    """
    Basic health check endpoint.
    """
    return {
        "status": "ok", 
        "service": "ai-backend",
        "database": "disconnected" # Placeholder until DB connectivity is implemented
    }
