from datetime import date
from typing import Any, Optional
from pydantic import BaseModel, Field


class AssistantChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000, description="Spending or analytics question")
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class AssistantChatResponse(BaseModel):
    answer: str
    tool_used: Optional[str] = None
    verified_data: Optional[Any] = None
