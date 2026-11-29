from datetime import date, datetime
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel, ConfigDict, Field
from app.domain.enums import GoalType, PeriodType, GoalStatus, ProgressStatus


class GoalBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=150)
    goal_type: GoalType
    period_type: PeriodType = PeriodType.MONTHLY
    target_amount: Decimal = Field(..., gt=0, decimal_places=2)
    category_id: Optional[str] = None
    is_recurring: bool = False
    notes: Optional[str] = None


class GoalCreate(GoalBase):
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class GoalUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=150)
    target_amount: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    category_id: Optional[str] = None
    status: Optional[GoalStatus] = None
    is_recurring: Optional[bool] = None
    notes: Optional[str] = None


class GoalRead(GoalBase):
    id: str
    user_id: str
    start_date: date
    end_date: date
    status: str
    category_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class GoalContributionCreate(BaseModel):
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    contribution_date: Optional[date] = None
    note: Optional[str] = Field(None, max_length=255)


class GoalContributionRead(BaseModel):
    id: str
    goal_id: str
    amount: Decimal
    contribution_date: date
    note: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class GoalProgressPeriod(BaseModel):
    type: str
    start: date
    end: date


class GoalProgress(BaseModel):
    goal_id: str
    title: str
    goal_type: str
    period: GoalProgressPeriod
    currency: str
    target: Decimal
    current: Decimal
    percent: Optional[float] = None
    projected_end_value: Decimal
    progress_status: str  # on_track | at_risk | off_track | achieved | exceeded
    days_remaining: int
    low_confidence: bool = False
