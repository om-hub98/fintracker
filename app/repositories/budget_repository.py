from datetime import date
from typing import Optional, List
from sqlalchemy.orm import Session, joinedload
from app.db.models import Budget, BudgetItem, Category
from app.schemas.budget import BudgetCreateOrUpdate, BudgetItemCreate
from app.domain.money import quantize
from app.core.errors import NotFoundError, ConflictError


class BudgetRepository:
    @staticmethod
    def get_by_period_start(
        db: Session,
        user_id: str,
        period_start: date,
    ) -> Optional[Budget]:
        return (
            db.query(Budget)
            .options(
                joinedload(Budget.items).joinedload(BudgetItem.category)
            )
            .filter(
                Budget.user_id == user_id,
                Budget.period_start == period_start,
            )
            .first()
        )

    @staticmethod
    def save(
        db: Session,
        user_id: str,
        period_start: date,
        payload: BudgetCreateOrUpdate,
    ) -> Budget:
        budget = (
            db.query(Budget)
            .filter(Budget.user_id == user_id, Budget.period_start == period_start)
            .first()
        )

        if not budget:
            budget = Budget(
                user_id=user_id,
                period_start=period_start,
                planned_income=quantize(payload.planned_income) if payload.planned_income is not None else None,
                savings_target=quantize(payload.savings_target) if payload.savings_target is not None else None,
                notes=payload.notes,
            )
            db.add(budget)
            db.flush()
        else:
            budget.planned_income = quantize(payload.planned_income) if payload.planned_income is not None else None
            budget.savings_target = quantize(payload.savings_target) if payload.savings_target is not None else None
            budget.notes = payload.notes
            # Delete existing items for idempotent replacement
            db.query(BudgetItem).filter(BudgetItem.budget_id == budget.id).delete(synchronize_session=False)
            db.flush()

        # Add new items
        for item in payload.items:
            db_item = BudgetItem(
                budget_id=budget.id,
                category_id=item.category_id,
                amount=quantize(item.amount),
                rollover=item.rollover,
            )
            db.add(db_item)

        db.commit()
        return BudgetRepository.get_by_period_start(db, user_id, period_start)

    @staticmethod
    def copy(
        db: Session,
        user_id: str,
        target_start: date,
        source_start: date,
    ) -> Budget:
        source_budget = BudgetRepository.get_by_period_start(db, user_id, source_start)
        if not source_budget:
            raise NotFoundError(f"Source budget for '{source_start}' not found")

        items_to_copy = [
            BudgetItemCreate(
                category_id=item.category_id,
                amount=item.amount,
                rollover=item.rollover,
            )
            for item in source_budget.items
        ]

        payload = BudgetCreateOrUpdate(
            planned_income=source_budget.planned_income,
            savings_target=source_budget.savings_target,
            notes=source_budget.notes,
            items=items_to_copy,
        )

        return BudgetRepository.save(db, user_id, target_start, payload)

    @staticmethod
    def delete(db: Session, user_id: str, period_start: date) -> bool:
        budget = (
            db.query(Budget)
            .filter(Budget.user_id == user_id, Budget.period_start == period_start)
            .first()
        )
        if not budget:
            return False
        db.delete(budget)
        db.commit()
        return True
