from datetime import date
from decimal import Decimal
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from app.db.models import User, Transaction, RecurringRule
from app.domain.periods import Period
from app.domain.enums import PeriodType
from app.domain.money import quantize, ZERO
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.recurring import ForecastMonthEndResponse
from app.services.recurring_service import RecurringService


class ForecastService:
    def __init__(self, db: Session):
        self.db = db
        self.recurring_service = RecurringService(db)

    def forecast_month_end(
        self,
        user_id: str,
        today: Optional[date] = None,
    ) -> ForecastMonthEndResponse:
        """
        Calculates projected month-end income, expense, and net savings.
        projected_expense = actual_expense_to_date + recurring_expenses_still_due + (variable_daily_rate * remaining_days)
        variable_daily_rate = non_recurring_expense_to_date / elapsed_days
        """
        if today is None:
            today = date.today()

        user = self.db.query(User).filter(User.id == user_id).first()
        currency = user.base_currency if user and user.base_currency else "INR"

        period = Period.for_date(PeriodType.MONTHLY, today)
        elapsed_days = period.elapsed_days(today)
        remaining_days = period.remaining_days(today)
        month_str = f"{period.start.year:04d}-{period.start.month:02d}"

        # Fetch countable transactions to date in this month
        actual_txs = TransactionRepository.countable(
            self.db,
            user_id,
            start_date=period.start,
            end_date=today,
        ).all()

        actual_income_to_date = ZERO
        actual_expense_to_date = ZERO
        non_recurring_expense_to_date = ZERO
        non_recurring_income_to_date = ZERO

        for tx in actual_txs:
            amt = quantize(tx.amount)
            if tx.transaction_type == "income":
                actual_income_to_date += amt
                if not tx.recurring_rule_id:
                    non_recurring_income_to_date += amt
            elif tx.transaction_type == "expense":
                actual_expense_to_date += amt
                if not tx.recurring_rule_id:
                    non_recurring_expense_to_date += amt

        # Find recurring expenses and income still due in the remaining days of this month
        recurring_income_due = ZERO
        recurring_expense_due = ZERO

        if remaining_days > 0:
            active_rules = (
                self.db.query(RecurringRule)
                .filter(RecurringRule.user_id == user_id, RecurringRule.is_active.is_(True))
                .all()
            )
            for rule in active_rules:
                due_dates = self.recurring_service.calculate_due_dates(
                    rule,
                    start_from=today,
                    until=period.end,
                )
                amt = quantize(rule.amount)
                for due_date in due_dates:
                    # Exclude if already materialized today
                    if due_date == today and rule.last_materialized_on == today:
                        continue
                    if rule.transaction_type == "income":
                        recurring_income_due += amt
                    else:
                        recurring_expense_due += amt

        # Calculate variable daily rates
        if elapsed_days > 0:
            variable_expense_daily_rate = non_recurring_expense_to_date / Decimal(str(elapsed_days))
            variable_income_daily_rate = non_recurring_income_to_date / Decimal(str(elapsed_days))
        else:
            variable_expense_daily_rate = ZERO
            variable_income_daily_rate = ZERO

        projected_variable_expense = variable_expense_daily_rate * Decimal(str(remaining_days))
        projected_variable_income = variable_income_daily_rate * Decimal(str(remaining_days))

        projected_expense = quantize(
            actual_expense_to_date + recurring_expense_due + projected_variable_expense
        )
        projected_income = quantize(
            actual_income_to_date + recurring_income_due + projected_variable_income
        )
        projected_net_savings = projected_income - projected_expense

        assumptions: Dict[str, Any] = {
            "period_start": str(period.start),
            "period_end": str(period.end),
            "today": str(today),
            "elapsed_days": elapsed_days,
            "remaining_days": remaining_days,
            "total_days": period.total_days(),
            "variable_expense_daily_rate": str(quantize(variable_expense_daily_rate)),
            "variable_income_daily_rate": str(quantize(variable_income_daily_rate)),
            "non_recurring_expense_to_date": str(non_recurring_expense_to_date),
            "non_recurring_income_to_date": str(non_recurring_income_to_date),
        }

        return ForecastMonthEndResponse(
            month=month_str,
            currency=currency,
            projected_income=projected_income,
            actual_income_to_date=actual_income_to_date,
            recurring_income_due=recurring_income_due,
            projected_expense=projected_expense,
            actual_expense_to_date=actual_expense_to_date,
            recurring_expense_due=recurring_expense_due,
            projected_net_savings=projected_net_savings,
            variable_daily_rate=quantize(variable_expense_daily_rate),
            assumptions=assumptions,
        )
