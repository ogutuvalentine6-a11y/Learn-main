"""
AI Study Assistant — new router, additive only.
Endpoints:
  POST /api/study-assistant/chat
Does NOT touch existing DB models. Zero side effects.
"""
from fastapi import APIRouter
from pydantic import BaseModel

from app.ai.service import AIService

router = APIRouter(prefix="/api/study-assistant", tags=["study-assistant"])


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    context: str = ""
    history: list[ChatMessage] = []


class ChatResponse(BaseModel):
    reply: str


@router.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest) -> ChatResponse:
    svc = AIService()
    reply = await svc.chat(
        message=payload.message,
        history=[m.model_dump() for m in payload.history],
        context=payload.context,
    )
    return ChatResponse(reply=reply)


@router.get("/health")
async def health() -> dict:
    """Lets the frontend confirm this router is live without calling the AI."""
    from app.ai.providers.base import get_provider
    return {"status": "ok", "provider": type(get_provider()).__name__}
