from decimal import Decimal
from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.db.models import Transaction
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.payment import OrderCreateRequest, OrderCreateResponse, OrderCaptureResponse
from app.schemas.transaction import TransactionCreate
from app.integrations.paypal.client import paypal_client
from app.services.categorization_service import CategorizationService
from app.core.logging import logger


class PaymentService:
    def __init__(self, db: Session):
        self.db = db
        self.categorization = CategorizationService(db)

    async def create_order(self, req: OrderCreateRequest, user_id: str) -> OrderCreateResponse:
        """Creates a PayPal Sandbox checkout order."""
        result = await paypal_client.create_order(
            amount=f"{req.amount:.2f}",
            currency=req.currency,
            description=req.description or "FinTracker Purchase",
        )

        order_id = result.get("id")
        status_val = result.get("status", "CREATED")
        approval_url = None
        for link in result.get("links", []):
            if link.get("rel") in ("approve", "approval_url"):
                approval_url = link.get("href")
                break

        return OrderCreateResponse(
            order_id=order_id,
            status=status_val,
            approval_url=approval_url,
        )

    async def capture_order(self, order_id: str, user_id: str) -> OrderCaptureResponse:
        """
        Captures an approved PayPal order idempotently.
        Ensures duplicate capture requests return the already persisted transaction.
        """
        # Step 1: Capture from PayPal
        try:
            capture_data = await paypal_client.capture_order(order_id)
        except Exception as e:
            logger.error("PayPal capture failed for order %s: %s", order_id, e)
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"PayPal order capture failed: {str(e)}",
            )

        order_status = capture_data.get("status")
        purchase_units = capture_data.get("purchase_units", [])
        if not purchase_units:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid PayPal capture response: missing purchase units",
            )

        payments = purchase_units[0].get("payments", {})
        captures = payments.get("captures", [])
        if not captures:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid PayPal capture response: missing capture details",
            )

        capture_item = captures[0]
        capture_id = capture_item.get("id")
        capture_status = capture_item.get("status", order_status)
        amount_val = Decimal(str(capture_item.get("amount", {}).get("value", "0.00")))
        currency_val = capture_item.get("amount", {}).get("currency_code", "USD").upper()

        # Step 2: Idempotency check - if already recorded, return existing transaction
        existing = TransactionRepository.get_by_paypal_capture_id(self.db, capture_id)
        if existing:
            logger.info("Idempotent hit: PayPal capture %s already persisted", capture_id)
            return OrderCaptureResponse(
                order_id=existing.paypal_order_id or order_id,
                capture_id=existing.paypal_capture_id,
                status=existing.status,
                transaction_id=existing.id,
                amount=existing.amount,
                currency=existing.currency,
            )

        # Step 3: Suggest category
        suggested_cat = self.categorization.suggest_category("PayPal Purchase")
        cat_id = suggested_cat.id if suggested_cat else None

        # Step 4: Persist verified transaction
        tx_create = TransactionCreate(
            paypal_order_id=order_id,
            paypal_capture_id=capture_id,
            amount=amount_val,
            currency=currency_val,
            transaction_type="expense",
            status=capture_status if capture_status == "COMPLETED" else "PENDING",
            merchant_name="PayPal Sandbox Merchant",
            category_id=cat_id,
        )
        saved_tx = TransactionRepository.create(self.db, tx_create, user_id=user_id)

        return OrderCaptureResponse(
            order_id=order_id,
            capture_id=capture_id,
            status=saved_tx.status,
            transaction_id=saved_tx.id,
            amount=saved_tx.amount,
            currency=saved_tx.currency,
        )
