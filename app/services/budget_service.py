from datetime import date
from decimal import Decimal
from typing import Optional, Dict
from sqlalchemy.orm import Session
from app.db.models import User, Category, Transaction
from app.domain.periods import Period
from app.domain.money import quantize, pct, ZERO
from app.domain.enums import BudgetStatus
from app.repositories.budget_repository import BudgetRepository
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.budget import (
    BudgetCreateOrUpdate,
    BudgetRead,
    BudgetItemRead,
    BudgetItemStatus,
    BudgetPeriodDict,
    BudgetStatusResponse,
)
from app.core.errors import NotFoundError


class BudgetService:
    def __init__(self, db: Session):
        self.db = db

    def get_budget(self, user_id: str, yyyy_mm: str) -> BudgetRead:
        period = Period.from_month_str(yyyy_mm)
        budget = BudgetRepository.get_by_period_start(self.db, user_id, period.start)
        if not budget:
            raise NotFoundError(f"Budget for month '{yyyy_mm}' not found")
        return self._to_read_schema(budget)

    def save_budget(self, user_id: str, yyyy_mm: str, payload: BudgetCreateOrUpdate) -> BudgetRead:
        period = Period.from_month_str(yyyy_mm)
        budget = BudgetRepository.save(self.db, user_id, period.start, payload)
        return self._to_read_schema(budget)

    def copy_from(self, user_id: str, target_yyyy_mm: str, source_yyyy_mm: str) -> BudgetRead:
        target_period = Period.from_month_str(target_yyyy_mm)
        source_period = Period.from_month_str(source_yyyy_mm)
        budget = BudgetRepository.copy(self.db, user_id, target_period.start, source_period.start)
        return self._to_read_schema(budget)

    def delete_budget(self, user_id: str, yyyy_mm: str) -> bool:
        period = Period.from_month_str(yyyy_mm)
        deleted = BudgetRepository.delete(self.db, user_id, period.start)
        if not deleted:
            raise NotFoundError(f"Budget for month '{yyyy_mm}' not found")
        return True

    def get_budget_status(
        self,
        user_id: str,
        yyyy_mm: str,
        today: Optional[date] = None,
    ) -> BudgetStatusResponse:
        if today is None:
            today = date.today()

        period = Period.from_month_str(yyyy_mm)
        budget = BudgetRepository.get_by_period_start(self.db, user_id, period.start)

        user = self.db.query(User).filter(User.id == user_id).first()
        currency = user.base_currency if user and user.base_currency else "INR"

        # Countable transactions in this month
        countable_txs = TransactionRepository.countable(
            self.db,
            user_id,
            start_date=period.start,
            end_date=period.end,
        ).all()

        actual_income = ZERO
        category_spend: Dict[str, Decimal] = {}
        total_spent = ZERO

        for tx in countable_txs:
            amt = quantize(tx.amount)
            if tx.transaction_type == "income":
                actual_income += amt
            elif tx.transaction_type == "expense":
                total_spent += amt
                cat_key = tx.category_id or "uncategorized"
                category_spend[cat_key] = category_spend.get(cat_key, ZERO) + amt

        budget_items_status = []
        budgeted_category_ids = set()
        total_budgeted = ZERO

        elapsed = period.elapsed_days(today)
        remaining = period.remaining_days(today)

        if budget:
            for item in budget.items:
                budgeted_category_ids.add(item.category_id)
                item_budgeted = quantize(item.amount)
                total_budgeted += item_budgeted

                cat_spent = category_spend.get(item.category_id, ZERO)
                cat_remaining = item_budgeted - cat_spent
                percent_used = pct(cat_spent, item_budgeted)

                # Determine status: ok < 80%, warning 80-100%, over > 100%
                if percent_used is None or percent_used < 80.0:
                    status_str = BudgetStatus.OK.value
                elif percent_used <= 100.0:
                    status_str = BudgetStatus.WARNING.value
                else:
                    status_str = BudgetStatus.OVER.value

                # Projected spend
                if elapsed > 0:
                    proj = quantize(cat_spent + (cat_spent / Decimal(str(elapsed))) * Decimal(str(remaining)))
                else:
                    proj = cat_spent

                cat_name = item.category.name if item.category else "Unknown"
                budget_items_status.append(
                    BudgetItemStatus(
                        category_id=item.category_id,
                        category=cat_name,
                        budgeted=item_budgeted,
                        spent=cat_spent,
                        remaining=cat_remaining,
                        percent_used=percent_used,
                        status=status_str,
                        projected_spend=proj,
                    )
                )

        # Unbudgeted spend is spending in categories with no budget item
        unbudgeted_spent = ZERO
        for cat_id, spent_amt in category_spend.items():
            if cat_id not in budgeted_category_ids:
                unbudgeted_spent += spent_amt

        planned_income = budget.planned_income if budget and budget.planned_income is not None else None

        return BudgetStatusResponse(
            period=BudgetPeriodDict(type="monthly", start=period.start, end=period.end),
            currency=currency,
            planned_income=planned_income,
            actual_income=actual_income,
            total_budgeted=total_budgeted,
            total_spent=total_spent,
            unbudgeted_spent=unbudgeted_spent,
            items=budget_items_status,
        )

    def _to_read_schema(self, budget) -> BudgetRead:
        items = [
            BudgetItemRead(
                id=item.id,
                budget_id=item.budget_id,
                category_id=item.category_id,
                category_name=item.category.name if item.category else None,
                amount=item.amount,
                rollover=item.rollover,
            )
            for item in budget.items
        ]
        return BudgetRead(
            id=budget.id,
            user_id=budget.user_id,
            period_start=budget.period_start,
            planned_income=budget.planned_income,
            savings_target=budget.savings_target,
            notes=budget.notes,
            items=items,
            created_at=budget.created_at,
            updated_at=budget.updated_at,
        )
