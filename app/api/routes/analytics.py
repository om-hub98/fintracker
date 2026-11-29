from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.api.dependencies import get_db, get_current_user
from app.schemas.analytics import (
    SpendingSummary,
    CategoryBreakdownResponse,
    TrendsResponse,
    PeriodComparisonResponse,
)
from app.schemas.transaction import TransactionRead
from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/summary", response_model=SpendingSummary)
def get_spending_summary(
    period: Optional[str] = Query(None, description="monthly, quarterly, yearly, custom"),
    anchor: Optional[date] = Query(None, description="Anchor date for relative period resolution"),
    start_date: Optional[date] = Query(None, description="Explicit start date (inclusive)"),
    end_date: Optional[date] = Query(None, description="Explicit end date (inclusive)"),
    currency: Optional[str] = Query(None, description="Override currency"),
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Retrieve financial summary: total expenses, income, net savings, and savings rate."""
    service = AnalyticsService(db)
    return service.get_summary(
        user_id=user_id,
        period_type=period,
        anchor=anchor,
        start_date=start_date,
        end_date=end_date,
        currency=currency,
    )


@router.get("/categories", response_model=CategoryBreakdownResponse)
def get_category_breakdown(
    period: Optional[str] = Query(None, description="monthly, quarterly, yearly, custom"),
    anchor: Optional[date] = Query(None, description="Anchor date for relative period resolution"),
    start_date: Optional[date] = Query(None, description="Explicit start date (inclusive)"),
    end_date: Optional[date] = Query(None, description="Explicit end date (inclusive)"),
    currency: Optional[str] = Query(None, description="Override currency"),
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Retrieve spending aggregated by category with share percentage."""
    service = AnalyticsService(db)
    return service.get_category_breakdown(
        user_id=user_id,
        period_type=period,
        anchor=anchor,
        start_date=start_date,
        end_date=end_date,
        currency=currency,
    )


@router.get("/largest", response_model=List[TransactionRead])
def get_largest_expenses(
    limit: int = Query(5, ge=1, le=50),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Retrieve top-N largest individual expenses."""
    service = AnalyticsService(db)
    return service.get_largest_transactions(
        user_id=user_id,
        limit=limit,
        start_date=start_date,
        end_date=end_date,
    )


@router.get("/trends", response_model=TrendsResponse)
def get_trends(
    months: int = Query(6, ge=1, le=36, description="Number of historical months to return"),
    anchor: Optional[date] = Query(None, description="Anchor date for trend series"),
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Retrieve month-by-month historical income, expense, and savings trends."""
    service = AnalyticsService(db)
    return service.get_trends(user_id=user_id, months_count=months, anchor=anchor)


@router.get("/compare", response_model=PeriodComparisonResponse)
def compare_periods(
    period: str = Query("monthly", description="monthly, quarterly, yearly"),
    anchor: Optional[date] = Query(None, description="Anchor date for target period"),
    comparison_type: str = Query("previous_period", description="previous_period or same_period_last_year"),
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Compare spending and income between periods, including category-level deltas."""
    service = AnalyticsService(db)
    return service.compare_periods(
        user_id=user_id,
        period_type=period,
        anchor=anchor,
        comparison_type=comparison_type,
    )
