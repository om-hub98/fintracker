from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class CategoryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    transaction_type: str = Field(default="expense", pattern="^(expense|income)$")
    icon: Optional[str] = Field(None, max_length=50)
    color: Optional[str] = Field(None, max_length=20)


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    icon: Optional[str] = Field(None, max_length=50)
    color: Optional[str] = Field(None, max_length=20)
    is_archived: Optional[bool] = None


class CategoryRead(CategoryBase):
    id: str
    user_id: Optional[str] = None
    is_archived: bool = False

    model_config = ConfigDict(from_attributes=True)


class TransactionBase(BaseModel):
    amount: Decimal = Field(..., gt=0, decimal_places=2, description="Monetary amount")
    currency: str = Field(default="INR", min_length=3, max_length=3, description="3-letter currency code")
    transaction_type: str = Field(default="expense", pattern="^(expense|income)$")
    status: str = Field(default="COMPLETED", description="Transaction status")
    merchant_name: Optional[str] = Field(None, max_length=255)
    category_id: Optional[str] = None
    transaction_date: Optional[datetime] = None
    source: str = Field(default="manual", pattern="^(manual|recurring|import)$")
    notes: Optional[str] = None


class TransactionCreate(TransactionBase):
    recurring_rule_id: Optional[str] = None


class TransactionUpdate(BaseModel):
    amount: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    currency: Optional[str] = Field(None, min_length=3, max_length=3)
    transaction_type: Optional[str] = Field(None, pattern="^(expense|income)$")
    status: Optional[str] = None
    merchant_name: Optional[str] = Field(None, max_length=255)
    category_id: Optional[str] = None
    transaction_date: Optional[datetime] = None
    notes: Optional[str] = None


class TransactionRead(TransactionBase):
    id: str
    user_id: str
    recurring_rule_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    category: Optional[CategoryRead] = None

    model_config = ConfigDict(from_attributes=True)


class TransactionFilter(BaseModel):
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    category_id: Optional[str] = None
    transaction_type: Optional[str] = None
    currency: Optional[str] = None
    status: Optional[str] = None
    query: Optional[str] = None
    limit: int = Field(default=50, ge=1, le=200)
    offset: int = Field(default=0, ge=0)


class BulkCategorizeRequest(BaseModel):
    transaction_ids: List[str]
    category_id: str


class BulkCategorizeResponse(BaseModel):
    updated_count: int
