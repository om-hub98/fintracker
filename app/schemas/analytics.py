from datetime import date
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, Field


class PeriodInfo(BaseModel):
    type: str
    start: date
    end: date


class SpendingSummary(BaseModel):
    period: Optional[PeriodInfo] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    currency: str = "INR"
    total_expenses: Decimal = Field(default=Decimal("0.00"), decimal_places=2)
    total_income: Decimal = Field(default=Decimal("0.00"), decimal_places=2)
    net_savings: Decimal = Field(default=Decimal("0.00"), decimal_places=2)
    savings_rate: Optional[float] = None
    transaction_count: int = 0


class CategoryBreakdownItem(BaseModel):
    category_id: Optional[str] = None
    category_name: str
    total_amount: Decimal = Field(..., decimal_places=2)
    percentage: float = 0.0
    transaction_count: int = 0


class CategoryBreakdownResponse(BaseModel):
    period: Optional[PeriodInfo] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    currency: str = "INR"
    total_expenses: Decimal = Field(default=Decimal("0.00"), decimal_places=2)
    categories: List[CategoryBreakdownItem] = []


class TrendItem(BaseModel):
    month: str  # YYYY-MM
    income: Decimal = Field(default=Decimal("0.00"), decimal_places=2)
    expense: Decimal = Field(default=Decimal("0.00"), decimal_places=2)
    net: Decimal = Field(default=Decimal("0.00"), decimal_places=2)
    savings_rate: Optional[float] = None


class TrendsResponse(BaseModel):
    currency: str = "INR"
    trends: List[TrendItem] = []


class CategoryDeltaItem(BaseModel):
    category_id: Optional[str] = None
    category_name: str
    current_amount: Decimal
    previous_amount: Decimal
    delta_amount: Decimal
    percent_change: Optional[float] = None


class PeriodComparisonResponse(BaseModel):
    currency: str = "INR"
    comparison_type: str  # previous_period | same_period_last_year
    current_period: PeriodInfo
    previous_period: PeriodInfo
    income_delta: Decimal
    expense_delta: Decimal
    net_delta: Decimal
    category_deltas: List[CategoryDeltaItem] = []
