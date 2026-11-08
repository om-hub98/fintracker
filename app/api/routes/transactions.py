from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.api.dependencies import get_db, get_current_user
from app.schemas.transaction import TransactionRead, TransactionCreate, TransactionFilter, CategoryRead
from app.services.transaction_service import TransactionService

router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.get("", response_model=List[TransactionRead])
def list_transactions(
    start_date: Optional[datetime] = Query(None, description="Filter from date"),
    end_date: Optional[datetime] = Query(None, description="Filter to date"),
    category_id: Optional[str] = Query(None),
    transaction_type: Optional[str] = Query(None, pattern="^(expense|income)$"),
    currency: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """List transactions for the authenticated user with filters and pagination."""
    service = TransactionService(db)
    filters = TransactionFilter(
        start_date=start_date,
        end_date=end_date,
        category_id=category_id,
        transaction_type=transaction_type,
        currency=currency,
        status=status_filter,
        limit=limit,
        offset=offset,
    )
    items, _ = service.list_transactions(user_id=user_id, filters=filters)
    return items


@router.post("", response_model=TransactionRead, status_code=status.HTTP_201_CREATED)
def create_transaction(
    payload: TransactionCreate,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Record a transaction for the authenticated user."""
    service = TransactionService(db)
    return service.create_transaction(data=payload, user_id=user_id)


@router.get("/categories", response_model=List[CategoryRead])
def list_categories(
    db: Session = Depends(get_db),
):
    """List available categories."""
    service = TransactionService(db)
    return service.list_categories()
