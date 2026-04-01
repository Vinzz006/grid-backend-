from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from services.ai_service import ai_service
from services.simulator import simulator

router = APIRouter()

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[ChatMessage]

class AnalyzeRequest(BaseModel):
    data: Optional[Dict[str, Any]] = None

@router.post("/chat")
async def chat_with_ai(request: ChatRequest):
    if not ai_service.is_available():
        raise HTTPException(status_code=503, detail="AI Service not configured (Missing API Key)")
    
    # Enrich the conversation with current system state context if it's the first message
    system_context = ""
    if len(request.messages) == 1:
        readings = simulator.get_current_readings()
        system_context = f"""
        You are 'GreenGrid Assistant', an AI specialized in sustainable energy management for a microgrid campus.
        The current system state is:
        - Solar: {readings.get('solar_kw')} kW
        - Wind: {readings.get('wind_kw')} kW
        - Battery SOC: {readings.get('battery_soc')}%
        - Grid Power: {readings.get('grid_kw')} kW
        - Total Load: {readings.get('load_kw')} kW
        - Renewable %. {readings.get('renewable_pct')}%
        - Status: {'Optimized' if readings.get('renewable_pct') > 50 else 'High Grid Reliance'}
        
        Answer user questions naturally, helpfully, and with a focus on energy efficiency.
        """

    messages = [{"role": m.role, "content": m.content} for m in request.messages]
    response = await ai_service.get_chat_response(messages, system_context)
    return {"response": response}

@router.get("/analyze")
async def analyze_current_state():
    if not ai_service.is_available():
        raise HTTPException(status_code=503, detail="AI Service not configured")
    
    readings = simulator.get_current_readings()
    analysis = await ai_service.analyze_energy_data(readings)
    return {"analysis": analysis}
