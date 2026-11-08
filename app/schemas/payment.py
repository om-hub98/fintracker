from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, Field


class OrderCreateRequest(BaseModel):
    amount: Decimal = Field(..., gt=0, decimal_places=2, description="Monetary amount to charge")
    currency: str = Field(default="USD", min_length=3, max_length=3)
    description: Optional[str] = Field("FinTracker Purchase", max_length=255)
    category_id: Optional[str] = None
    merchant_name: Optional[str] = "PayPal Merchant"


class OrderCreateResponse(BaseModel):
    order_id: str
    status: str
    approval_url: Optional[str] = None


class OrderCaptureResponse(BaseModel):
    order_id: str
    capture_id: str
    status: str
    transaction_id: str
    amount: Decimal
    currency: str
