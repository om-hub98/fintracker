from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.api.dependencies import get_db, get_current_user
from app.schemas.payment import OrderCreateRequest, OrderCreateResponse, OrderCaptureResponse
from app.services.payment_service import PaymentService

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post("/orders", response_model=OrderCreateResponse, status_code=status.HTTP_201_CREATED)
async def create_paypal_order(
    payload: OrderCreateRequest,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """
    Creates a PayPal Sandbox order.
    Returns the order ID and approval URL for client checkout.
    """
    service = PaymentService(db)
    return await service.create_order(payload, user_id=user_id)


@router.post("/orders/{order_id}/capture", response_model=OrderCaptureResponse)
async def capture_paypal_order(
    order_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """
    Captures an approved PayPal order and saves the transaction record idempotently.
    """
    service = PaymentService(db)
    return await service.capture_order(order_id=order_id, user_id=user_id)
