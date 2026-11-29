from datetime import date
from typing import Optional
from sqlalchemy.orm import Session
from app.db.models import User
from app.domain.periods import Period
from app.domain.enums import PeriodType
from app.schemas.analytics import PeriodInfo
from app.schemas.overview import OverviewResponse
from app.services.analytics_service import AnalyticsService
from app.services.budget_service import BudgetService
from app.services.goal_service import GoalService
from app.services.forecast_service import ForecastService
from app.services.recurring_service import RecurringService


class OverviewService:
    def __init__(self, db: Session):
        self.db = db
        self.analytics_service = AnalyticsService(db)
        self.budget_service = BudgetService(db)
        self.goal_service = GoalService(db)
        self.forecast_service = ForecastService(db)
        self.recurring_service = RecurringService(db)

    def get_overview(
        self,
        user_id: str,
        period_type: str = "monthly",
        anchor: Optional[date] = None,
        today: Optional[date] = None,
    ) -> OverviewResponse:
        """
        Assembles comprehensive single dashboard aggregate:
        - Financial summary & savings rate
        - Top category expenses
        - Budget vs actual performance
        - Active goal progress
        - Month-end forecast
        - Upcoming bills & recurring income
        """
        if today is None:
            today = date.today()

        user = self.db.query(User).filter(User.id == user_id).first()
        currency = user.base_currency if user and user.base_currency else "INR"

        period = Period.for_date(PeriodType(period_type), anchor or today)
        period_info = PeriodInfo(type=period.type.value, start=period.start, end=period.end)

        # 1. Summary & Categories
        summary = self.analytics_service.get_summary(
            user_id=user_id,
            start_date=period.start,
            end_date=period.end,
            currency=currency,
        )
        cat_breakdown = self.analytics_service.get_category_breakdown(
            user_id=user_id,
            start_date=period.start,
            end_date=period.end,
            currency=currency,
        )
        top_categories = cat_breakdown.categories[:5]

        # 2. Budget Health (for monthly periods)
        budget_health = None
        if period.type == PeriodType.MONTHLY:
            month_str = f"{period.start.year:04d}-{period.start.month:02d}"
            try:
                budget_health = self.budget_service.get_budget_status(
                    user_id=user_id,
                    yyyy_mm=month_str,
                    today=today,
                )
            except Exception:
                budget_health = None

        # 3. Active Goal Progress
        goal_progress = self.goal_service.list_active_progress(user_id=user_id, today=today)

        # 4. Month-end Forecast
        forecast = self.forecast_service.forecast_month_end(user_id=user_id, today=today)

        # 5. Upcoming Bills (next 30 days)
        upcoming_bills = self.recurring_service.get_upcoming(user_id=user_id, days=30, today=today)

        return OverviewResponse(
            period=period_info,
            currency=currency,
            summary=summary,
            top_categories=top_categories,
            budget_health=budget_health,
            goal_progress=goal_progress,
            forecast=forecast,
            upcoming_bills=upcoming_bills,
        )
