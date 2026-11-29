from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.api.dependencies import get_db, get_current_user
from app.schemas.transaction import (
    TransactionRead,
    TransactionCreate,
    TransactionUpdate,
    TransactionFilter,
    CategoryRead,
    CategoryCreate,
    CategoryUpdate,
    BulkCategorizeRequest,
    BulkCategorizeResponse,
)
from app.services.transaction_service import TransactionService

router = APIRouter(tags=["Transactions & Categories"])


# --- Categories Routes (defined before parameterized routes) ---

@router.get("/categories", response_model=List[CategoryRead])
@router.get("/transactions/categories", response_model=List[CategoryRead], include_in_schema=False)
def list_categories(
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """List available categories (system defaults and user custom categories)."""
    service = TransactionService(db)
    return service.list_categories(user_id=user_id)


@router.post("/categories", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
def create_category(
    payload: CategoryCreate,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Create a new custom category."""
    service = TransactionService(db)
    return service.create_category(user_id=user_id, data=payload)


@router.patch("/categories/{category_id}", response_model=CategoryRead)
def update_category(
    category_id: str,
    payload: CategoryUpdate,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Update a custom category."""
    service = TransactionService(db)
    return service.update_category(user_id=user_id, category_id=category_id, data=payload)


# --- Bulk Actions ---

@router.post("/transactions/bulk-categorize", response_model=BulkCategorizeResponse)
def bulk_categorize_transactions(
    payload: BulkCategorizeRequest,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Apply a category to multiple transactions at once."""
    service = TransactionService(db)
    count = service.bulk_categorize(
        user_id=user_id,
        transaction_ids=payload.transaction_ids,
        category_id=payload.category_id,
    )
    return BulkCategorizeResponse(updated_count=count)


# --- Transactions CRUD ---

@router.get("/transactions", response_model=List[TransactionRead])
def list_transactions(
    start_date: Optional[datetime] = Query(None, description="Filter from date"),
    end_date: Optional[datetime] = Query(None, description="Filter to date"),
    category_id: Optional[str] = Query(None),
    transaction_type: Optional[str] = Query(None, pattern="^(expense|income)$"),
    currency: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    q: Optional[str] = Query(None, alias="q", description="Search merchant name or notes"),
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
        query=q,
        limit=limit,
        offset=offset,
    )
    items, _ = service.list_transactions(user_id=user_id, filters=filters)
    return items


@router.post("/transactions", response_model=TransactionRead, status_code=status.HTTP_201_CREATED)
def create_transaction(
    payload: TransactionCreate,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Record a transaction for the authenticated user."""
    service = TransactionService(db)
    return service.create_transaction(user_id=user_id, data=payload)


@router.get("/transactions/{transaction_id}", response_model=TransactionRead)
def get_transaction(
    transaction_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Get a single transaction by ID."""
    service = TransactionService(db)
    return service.get_transaction(user_id=user_id, transaction_id=transaction_id)


@router.patch("/transactions/{transaction_id}", response_model=TransactionRead)
def update_transaction(
    transaction_id: str,
    payload: TransactionUpdate,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Update a transaction."""
    service = TransactionService(db)
    return service.update_transaction(user_id=user_id, transaction_id=transaction_id, data=payload)


@router.delete("/transactions/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction(
    transaction_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Delete a transaction."""
    service = TransactionService(db)
    service.delete_transaction(user_id=user_id, transaction_id=transaction_id)
    return None
