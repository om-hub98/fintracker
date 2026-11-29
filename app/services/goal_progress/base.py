from abc import ABC, abstractmethod
from datetime import date
from decimal import Decimal
from typing import Tuple
from sqlalchemy.orm import Session
from app.db.models import Goal, User
from app.domain.periods import Period
from app.domain.enums import PeriodType, ProgressStatus
from app.domain.money import quantize, pct, ZERO
from app.schemas.goal import GoalProgress, GoalProgressPeriod


class ProgressStrategy(ABC):
    @abstractmethod
    def compute(self, goal: Goal, today: date, db: Session, user: User) -> GoalProgress:
        """Computes progress, projections, and alert status for a goal."""
        pass

    @staticmethod
    def get_period(goal: Goal) -> Period:
        return Period(
            type=PeriodType(goal.period_type),
            start=goal.start_date,
            end=goal.end_date,
        )

    @staticmethod
    def evaluate_projection_and_status(
        current: Decimal,
        target: Decimal,
        period: Period,
        today: date,
        higher_is_better: bool = True,
    ) -> Tuple[Decimal, str, int, bool]:
        """
        Calculates projected_end_value, progress_status, days_remaining, and low_confidence.
        """
        elapsed_days = period.elapsed_days(today)
        remaining_days = period.remaining_days(today)
        low_confidence = elapsed_days < 7

        if elapsed_days > 0:
            daily_run_rate = current / Decimal(str(elapsed_days))
            projected = quantize(current + daily_run_rate * Decimal(str(remaining_days)))
        else:
            projected = current

        if higher_is_better:
            if current >= target:
                status = ProgressStatus.ACHIEVED.value
            elif projected >= target:
                status = ProgressStatus.ON_TRACK.value
            elif projected >= quantize(target * Decimal("0.80")):
                status = ProgressStatus.AT_RISK.value
            else:
                status = ProgressStatus.OFF_TRACK.value
        else:
            if current > target:
                status = ProgressStatus.EXCEEDED.value
            elif projected <= target:
                status = ProgressStatus.ON_TRACK.value
            elif projected <= quantize(target * Decimal("1.10")):
                status = ProgressStatus.AT_RISK.value
            else:
                status = ProgressStatus.OFF_TRACK.value

        return projected, status, remaining_days, low_confidence
