"""AI Assistant endpoints"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.data_service import DataService
from services.llm_service import LLMService
import os

router = APIRouter()

class ChatRequest(BaseModel):
    device_id: int
    message: str

class ChatResponse(BaseModel):
    response: str
    device_id: int

@router.post("/chat")
async def chat(request: ChatRequest):
    """Chat with KALMAN AI"""

    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(status_code=503, detail="LLM not configured")

    # Get device
    device = DataService.get_device_by_id(request.device_id)
    if device is None:
        raise HTTPException(status_code=404, detail="Device not found")

    # Build context
    context = {
        "device_id": int(device['device_id']),
        "device_type": device['device_type'],
        "manufacturer": device['manufacturer'],
        "country": device['country'],
        "risk_class": device['risk_class'],
        "risk_score": float(device['risk_score']),
        "priority": device['priority'],
        "usage_hours": float(device['usage_hours']),
        "temperature": float(device['temperature']),
        "vibration": float(device['vibration']),
        "error_code_count": int(device['error_code_count']),
        "service_age_days": int(device['service_age_days']),
        "recall_history_count": int(device['recall_history_count']),
        "failure_flag": int(device['failure_flag']),
        "top_drivers": ["error_code_count", "usage_hours", "temperature"]
    }

    # Get LLM response
    try:
        response = LLMService.get_response(context, request.message)
        return ChatResponse(response=response, device_id=request.device_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
