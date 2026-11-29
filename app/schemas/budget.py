from datetime import date, datetime
from decimal import Decimal
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, ConfigDict, Field


class BudgetItemBase(BaseModel):
    category_id: str
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    rollover: bool = False


class BudgetItemCreate(BudgetItemBase):
    pass


class BudgetItemRead(BudgetItemBase):
    id: str
    budget_id: str
    category_name: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class BudgetCreateOrUpdate(BaseModel):
    planned_income: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    savings_target: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    notes: Optional[str] = None
    items: List[BudgetItemCreate] = []


class BudgetRead(BaseModel):
    id: str
    user_id: str
    period_start: date
    planned_income: Optional[Decimal] = None
    savings_target: Optional[Decimal] = None
    notes: Optional[str] = None
    items: List[BudgetItemRead] = []
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BudgetItemStatus(BaseModel):
    category_id: str
    category: str
    budgeted: Decimal
    spent: Decimal
    remaining: Decimal
    percent_used: Optional[float] = None
    status: str  # ok | warning | over
    projected_spend: Decimal


class BudgetPeriodDict(BaseModel):
    type: str = "monthly"
    start: date
    end: date


class BudgetStatusResponse(BaseModel):
    period: BudgetPeriodDict
    currency: str
    planned_income: Optional[Decimal] = None
    actual_income: Decimal
    total_budgeted: Decimal
    total_spent: Decimal
    unbudgeted_spent: Decimal
    items: List[BudgetItemStatus]
