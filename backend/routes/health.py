"""Health check endpoint"""

from fastapi import APIRouter
import os

router = APIRouter()

@router.get("/health")
async def health_check():
    """System health status"""
    openai_key = os.getenv("OPENAI_API_KEY")

    return {
        "status": "online",
        "ml_engine": "ready",
        "data": "ready",
        "llm": "ready" if openai_key else "not_configured"
    }
