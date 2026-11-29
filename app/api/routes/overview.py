from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.api.dependencies import get_db, get_current_user
from app.schemas.overview import OverviewResponse
from app.schemas.recurring import ForecastMonthEndResponse
from app.services.overview_service import OverviewService
from app.services.forecast_service import ForecastService

router = APIRouter(tags=["Overview & Forecast"])


@router.get("/overview", response_model=OverviewResponse)
def get_dashboard_overview(
    period: str = Query("monthly", description="monthly, quarterly, yearly, custom"),
    anchor: Optional[date] = Query(None, description="Anchor date for relative period resolution"),
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Retrieve full dashboard aggregate: summary, top categories, budget health, goals, forecast, upcoming bills."""
    service = OverviewService(db)
    return service.get_overview(user_id=user_id, period_type=period, anchor=anchor)


@router.get("/forecast/month-end", response_model=ForecastMonthEndResponse)
def get_month_end_forecast(
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Retrieve projected month-end income, expenses, and net savings based on run-rate and recurring rules."""
    service = ForecastService(db)
    return service.forecast_month_end(user_id=user_id)
