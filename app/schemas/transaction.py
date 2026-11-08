from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class CategoryRead(BaseModel):
    id: str
    name: str
    transaction_type: str

    model_config = ConfigDict(from_attributes=True)


class TransactionBase(BaseModel):
    amount: Decimal = Field(..., gt=0, decimal_places=2, description="Monetary amount")
    currency: str = Field(default="USD", min_length=3, max_length=3, description="3-letter currency code")
    transaction_type: str = Field(default="expense", pattern="^(expense|income)$")
    status: str = Field(default="COMPLETED", description="Transaction status")
    merchant_name: Optional[str] = Field(None, max_length=255)
    category_id: Optional[str] = None
    transaction_date: Optional[datetime] = None


class TransactionCreate(TransactionBase):
    paypal_order_id: Optional[str] = None
    paypal_capture_id: Optional[str] = None


class TransactionRead(TransactionBase):
    id: str
    user_id: str
    paypal_order_id: Optional[str] = None
    paypal_capture_id: Optional[str] = None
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
    limit: int = Field(default=50, ge=1, le=200)
    offset: int = Field(default=0, ge=0)
