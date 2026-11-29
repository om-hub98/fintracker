from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from app.services.forecast_service import ForecastService
from app.services.recurring_service import RecurringService


class ForecastTools:
    @staticmethod
    def get_month_end_forecast(
        db: Session,
        user_id: str,
    ) -> Dict[str, Any]:
        """Tool to retrieve projected month-end income, expenses, and net savings."""
        service = ForecastService(db)
        fc = service.forecast_month_end(user_id=user_id)
        return fc.model_dump(mode="json")

    @staticmethod
    def get_upcoming_bills(
        db: Session,
        user_id: str,
        days: int = 14,
    ) -> Dict[str, Any]:
        """Tool to check upcoming recurring expenses and bills."""
        service = RecurringService(db)
        upcoming = service.get_upcoming(user_id=user_id, days=days)
        return upcoming.model_dump(mode="json")
