from datetime import date
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, Field


class SpendingSummary(BaseModel):
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    currency: str = "USD"
    total_expenses: Decimal = Field(default=Decimal("0.00"), decimal_places=2)
    total_income: Decimal = Field(default=Decimal("0.00"), decimal_places=2)
    transaction_count: int = 0


class CategoryBreakdownItem(BaseModel):
    category_id: Optional[str] = None
    category_name: str
    total_amount: Decimal = Field(..., decimal_places=2)
    percentage: float = 0.0
    transaction_count: int = 0


class CategoryBreakdownResponse(BaseModel):
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    currency: str = "USD"
    total_expenses: Decimal = Field(default=Decimal("0.00"), decimal_places=2)
    categories: List[CategoryBreakdownItem] = []
