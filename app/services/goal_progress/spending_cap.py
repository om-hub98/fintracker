from datetime import date
from decimal import Decimal
from sqlalchemy.orm import Session
from app.db.models import Goal, User
from app.domain.money import quantize, pct, ZERO
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.goal import GoalProgress, GoalProgressPeriod
from app.services.goal_progress.base import ProgressStrategy


class SpendingCapStrategy(ProgressStrategy):
    def compute(self, goal: Goal, today: date, db: Session, user: User) -> GoalProgress:
        period = self.get_period(goal)
        effective_end = min(today, goal.end_date)

        query = TransactionRepository.countable(
            db,
            user_id=goal.user_id,
            start_date=goal.start_date,
            end_date=effective_end,
            category_id=goal.category_id,
        )

        txs = query.all()
        current = sum(
            (quantize(tx.amount) for tx in txs if tx.transaction_type == "expense"),
            ZERO,
        )
        target = quantize(goal.target_amount)

        projected, progress_status, days_remaining, low_conf = self.evaluate_projection_and_status(
            current=current,
            target=target,
            period=period,
            today=today,
            higher_is_better=False,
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
