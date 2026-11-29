from datetime import date, datetime
from decimal import Decimal
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, ConfigDict, Field
from app.domain.enums import RecurringFrequency, TransactionType


class RecurringRuleBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=150)
    merchant_name: Optional[str] = Field(None, max_length=255)
    transaction_type: TransactionType = TransactionType.EXPENSE
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    category_id: Optional[str] = None
    frequency: RecurringFrequency = RecurringFrequency.MONTHLY
    day_of_period: int = Field(default=1, ge=1, le=31)
    start_date: date
    end_date: Optional[date] = None
    is_active: bool = True


class RecurringRuleCreate(RecurringRuleBase):
    pass


class RecurringRuleUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=150)
    merchant_name: Optional[str] = Field(None, max_length=255)
    transaction_type: Optional[TransactionType] = None
    amount: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    category_id: Optional[str] = None
    frequency: Optional[RecurringFrequency] = None
    day_of_period: Optional[int] = Field(None, ge=1, le=31)
    end_date: Optional[date] = None
    is_active: Optional[bool] = None


class RecurringRuleRead(RecurringRuleBase):
    id: str
    user_id: str
    last_materialized_on: Optional[date] = None
    category_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RecurringSuggestion(BaseModel):
    merchant_name: str
    transaction_type: str
    category_id: Optional[str] = None
    category_name: Optional[str] = None
    suggested_frequency: str
    estimated_amount: Decimal
    occurrences_count: int
    confidence_score: float
    last_date: date


class MaterializeResponse(BaseModel):
    created_transactions_count: int
    transaction_ids: List[str]


class UpcomingItem(BaseModel):
    rule_id: str
    title: str
    merchant_name: Optional[str] = None
    transaction_type: str
    amount: Decimal
    category_name: Optional[str] = None
    due_date: date


class UpcomingResponse(BaseModel):
    days: int
    total_expected_income: Decimal
    total_expected_expense: Decimal
    items: List[UpcomingItem]


class ForecastMonthEndResponse(BaseModel):
    month: str
    currency: str
    projected_income: Decimal
    actual_income_to_date: Decimal
    recurring_income_due: Decimal
    projected_expense: Decimal
    actual_expense_to_date: Decimal
    recurring_expense_due: Decimal
    projected_net_savings: Decimal
    variable_daily_rate: Decimal
    assumptions: Dict[str, Any]
