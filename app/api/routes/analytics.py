from datetime import date
from typing import Optional, List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.api.dependencies import get_db, get_current_user
from app.schemas.analytics import SpendingSummary, CategoryBreakdownResponse
from app.schemas.transaction import TransactionRead
from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/summary", response_model=SpendingSummary)
def get_spending_summary(
    start_date: Optional[date] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="End date (YYYY-MM-DD)"),
    currency: str = Query("USD", min_length=3, max_length=3),
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Calculates deterministic total income and expenses for the specified period."""
    service = AnalyticsService(db)
    return service.get_summary(
        user_id=user_id,
        start_date=start_date,
        end_date=end_date,
        currency=currency,
    )


@router.get("/categories", response_model=CategoryBreakdownResponse)
def get_category_breakdown(
    start_date: Optional[date] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="End date (YYYY-MM-DD)"),
    currency: str = Query("USD", min_length=3, max_length=3),
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Calculates category-wise spending totals and percentages for the user."""
    service = AnalyticsService(db)
    return service.get_category_breakdown(
        user_id=user_id,
        start_date=start_date,
        end_date=end_date,
        currency=currency,
    )


@router.get("/largest", response_model=List[TransactionRead])
def get_largest_expenses(
    limit: int = Query(5, ge=1, le=20),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Returns the highest expenses for the authenticated user."""
    service = AnalyticsService(db)
    return service.get_largest_transactions(
        user_id=user_id,
        limit=limit,
        start_date=start_date,
        end_date=end_date,
    )
