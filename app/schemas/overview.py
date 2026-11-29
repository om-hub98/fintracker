from typing import List, Optional
from pydantic import BaseModel
from app.schemas.analytics import SpendingSummary, CategoryBreakdownItem, PeriodInfo
from app.schemas.budget import BudgetStatusResponse
from app.schemas.goal import GoalProgress
from app.schemas.recurring import ForecastMonthEndResponse, UpcomingResponse


class OverviewResponse(BaseModel):
    period: PeriodInfo
    currency: str
    summary: SpendingSummary
    top_categories: List[CategoryBreakdownItem]
    budget_health: Optional[BudgetStatusResponse] = None
    goal_progress: List[GoalProgress] = []
    forecast: ForecastMonthEndResponse
    upcoming_bills: UpcomingResponse
