from datetime import date
from decimal import Decimal
from sqlalchemy.orm import Session
from app.db.models import Goal, User
from app.domain.money import quantize, pct, ZERO
from app.repositories.goal_repository import GoalRepository
from app.schemas.goal import GoalProgress, GoalProgressPeriod
from app.services.goal_progress.base import ProgressStrategy


class SinkingFundStrategy(ProgressStrategy):
    def compute(self, goal: Goal, today: date, db: Session, user: User) -> GoalProgress:
        period = self.get_period(goal)
        current = GoalRepository.get_contributions_total(db, goal.id)
        target = quantize(goal.target_amount)

        projected, progress_status, days_remaining, low_conf = self.evaluate_projection_and_status(
            current=current,
            target=target,
            period=period,
            today=today,
            higher_is_better=True,
        )

        return GoalProgress(
            goal_id=goal.id,
            title=goal.title,
            goal_type=goal.goal_type,
            period=GoalProgressPeriod(type=goal.period_type, start=goal.start_date, end=goal.end_date),
            currency=user.base_currency if user and user.base_currency else "INR",
            target=target,
            current=current,
            percent=pct(current, target),
            projected_end_value=projected,
            progress_status=progress_status,
            days_remaining=days_remaining,
            low_confidence=low_conf,
        )
