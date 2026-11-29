from datetime import date
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from app.services.analytics_service import AnalyticsService


class AnalyticsTools:
    @staticmethod
    def get_spending_summary(
        db: Session,
        user_id: str,
        period: Optional[str] = None,
        anchor: Optional[date] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        currency: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Read-only tool: Returns total expenses, income, net savings, and savings rate."""
        service = AnalyticsService(db)
        summary = service.get_summary(
            user_id=user_id,
            period_type=period,
            anchor=anchor,
            start_date=start_date,
            end_date=end_date,
            currency=currency,
        )
        return summary.model_dump(mode="json")

    @staticmethod
    def get_category_breakdown(
        db: Session,
        user_id: str,
        period: Optional[str] = None,
        anchor: Optional[date] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        currency: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Read-only tool: Returns category totals and percentages."""
        service = AnalyticsService(db)
        breakdown = service.get_category_breakdown(
            user_id=user_id,
            period_type=period,
            anchor=anchor,
            start_date=start_date,
            end_date=end_date,
            currency=currency,
        )
        return breakdown.model_dump(mode="json")

    @staticmethod
    def compare_periods(
        db: Session,
        user_id: str,
        period_type: str = "monthly",
        anchor: Optional[date] = None,
        comparison_type: str = "previous_period",
    ) -> Dict[str, Any]:
        """Read-only tool: Compares spending and income between periods with category deltas."""
        service = AnalyticsService(db)
        comp = service.compare_periods(
            user_id=user_id,
            period_type=period_type,
            anchor=anchor,
            comparison_type=comparison_type,
        )
        return comp.model_dump(mode="json")
