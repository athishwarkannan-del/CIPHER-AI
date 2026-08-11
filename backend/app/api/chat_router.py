from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Optional, Any
from app.agent.orchestrator import AgentOrchestrator
from app.tools import get_schema

router = APIRouter(prefix="/api/v1", tags=["Conversational AI Agent"])
orchestrator = AgentOrchestrator()

class ChatMessage(BaseModel):
    role: str # user or assistant
    content: str

class ChatRequest(BaseModel):
    message: str = Field(..., description="User natural language question", json_schema_extra={"example": "Show me the top 5 products by revenue."})
    history: Optional[list[ChatMessage]] = Field(default=[], description="Previous conversation turn history")

class ChatResponse(BaseModel):
    answer: str
    sql: Optional[str] = None
    sql_explanation: Optional[str] = None
    data: Optional[dict[str, Any]] = None
    chart: Optional[dict[str, Any]] = None
    diagram: Optional[dict[str, Any]] = None
    insights: list[str] = []
    tool_calls: list[dict[str, Any]] = []

@router.post("/chat", response_model=ChatResponse)
async def chat_with_agent(payload: ChatRequest):
    """
    Main conversational agent endpoint for Cipher AI.
    Processes natural language question -> Schema Introspection -> SQL -> Security Validation -> Query -> Chart/Diagram -> Explanation.
    """
    if not payload.message or not payload.message.strip():
        raise HTTPException(status_code=400, detail="User message cannot be empty.")

    try:
        history_list = [{"role": msg.role, "content": msg.content} for msg in payload.history] if payload.history else []
        response_dict = orchestrator.process_message(
            user_message=payload.message,
            chat_history=history_list
        )
        return response_dict
    except Exception as err:
        raise HTTPException(status_code=500, detail=f"Agent processing error: {str(err)}")

@router.get("/schema")
async def get_database_schema():
    """
    Returns complete database schema for the frontend Database Explorer.
    """
    try:
        return get_schema()
    except Exception as err:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve schema: {str(err)}")
