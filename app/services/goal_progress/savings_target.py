from datetime import date
from decimal import Decimal
from sqlalchemy.orm import Session
from app.db.models import Goal, User, Transaction
from app.domain.money import quantize, pct, ZERO
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.goal import GoalProgress, GoalProgressPeriod
from app.services.goal_progress.base import ProgressStrategy


class SavingsTargetStrategy(ProgressStrategy):
    def compute(self, goal: Goal, today: date, db: Session, user: User) -> GoalProgress:
        period = self.get_period(goal)
        effective_end = min(today, goal.end_date)

        # Countable transactions in [start, min(today, end)]
        txs = TransactionRepository.countable(
            db,
            user_id=goal.user_id,
            start_date=goal.start_date,
            end_date=effective_end,
        ).all()

        total_income = ZERO
        total_expense = ZERO
        for tx in txs:
            amt = quantize(tx.amount)
            if tx.transaction_type == "income":
                total_income += amt
            elif tx.transaction_type == "expense":
                total_expense += amt

        current = total_income - total_expense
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
