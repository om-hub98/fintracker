from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.dependencies import get_db, get_current_user
from app.schemas.assistant import AssistantChatRequest, AssistantChatResponse
from app.ai.agent import AIAssistantAgent

router = APIRouter(prefix="/assistant", tags=["Assistant"])


@router.post("/chat", response_model=AssistantChatResponse)
async def chat_with_assistant(
    payload: AssistantChatRequest,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """
    Ask a natural language financial question.
    Routes to deterministic read-only tools and explains the calculated results.
    """
    agent = AIAssistantAgent(db=db, user_id=user_id)
    return await agent.answer_question(
        question=payload.question,
        start_date=payload.start_date,
        end_date=payload.end_date,
    )
