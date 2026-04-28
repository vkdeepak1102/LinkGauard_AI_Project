from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional

from app.services.chat_service import get_chat_service

router = APIRouter()


# Request/Response models
class ChatRequest(BaseModel):
    query: str
    history: Optional[List[Dict[str, str]]] = None


class ChatResponse(BaseModel):
    answer: str
    error: Optional[str] = None


class TipOfDayResponse(BaseModel):
    tip: str


# Endpoints
@router.post("/ask", response_model=ChatResponse)
async def ask_chatbot(request: ChatRequest):
    """
    Main chat endpoint - sends a question to the AI chatbot.
    
    Args:
        query: User's question
        history: Optional chat history for context (last 5 messages)
        
    Returns:
        AI's response
    """
    if not request.query or len(request.query.strip()) == 0:
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    chat_service = get_chat_service()
    result = chat_service.chat(request.query, request.history)
    
    return ChatResponse(
        answer=result.get("answer", "I'm having trouble responding right now."),
        error=result.get("error")
    )


@router.get("/tip-of-the-day", response_model=TipOfDayResponse)
async def get_tip_of_the_day():
    """
    Get daily security tip.
    
    Returns:
        A single security tip
    """
    chat_service = get_chat_service()
    tip = chat_service.get_tip_of_the_day()
    
    return TipOfDayResponse(tip=tip)