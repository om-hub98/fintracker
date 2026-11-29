from datetime import date
from typing import Optional, List
from sqlalchemy.orm import Session, joinedload
from app.db.models import RecurringRule, Category
from app.schemas.recurring import RecurringRuleCreate, RecurringRuleUpdate
from app.domain.money import quantize
from app.core.errors import ConflictError


class RecurringRepository:
    @staticmethod
    def create(db: Session, user_id: str, data: RecurringRuleCreate) -> RecurringRule:
        existing = (
            db.query(RecurringRule)
            .filter(
                RecurringRule.user_id == user_id,
                RecurringRule.title == data.title,
                RecurringRule.frequency == data.frequency.value,
            )
            .first()
        )
        if existing:
            raise ConflictError(f"A recurring rule with title '{data.title}' and frequency '{data.frequency.value}' already exists")

        rule = RecurringRule(
            user_id=user_id,
            title=data.title,
            merchant_name=data.merchant_name,
            transaction_type=data.transaction_type.value,
            amount=quantize(data.amount),
            category_id=data.category_id,
            frequency=data.frequency.value,
            day_of_period=data.day_of_period,
            start_date=data.start_date,
            end_date=data.end_date,
            is_active=data.is_active,
        )
        db.add(rule)
        db.commit()
        db.refresh(rule)
        return rule

    @staticmethod
    def get_by_id(db: Session, user_id: str, rule_id: str) -> Optional[RecurringRule]:
        return (
            db.query(RecurringRule)
            .options(joinedload(RecurringRule.category))
            .filter(RecurringRule.id == rule_id, RecurringRule.user_id == user_id)
            .first()
        )

    @staticmethod
    def list(
        db: Session,
        user_id: str,
        is_active: Optional[bool] = None,
    ) -> List[RecurringRule]:
        query = (
            db.query(RecurringRule)
            .options(joinedload(RecurringRule.category))
            .filter(RecurringRule.user_id == user_id)
        )
        if is_active is not None:
            query = query.filter(RecurringRule.is_active == is_active)

        return query.order_by(RecurringRule.title.asc()).all()

    @staticmethod
    def update(
        db: Session,
        user_id: str,
        rule_id: str,
        data: RecurringRuleUpdate,
    ) -> Optional[RecurringRule]:
        rule = RecurringRepository.get_by_id(db, user_id, rule_id)
        if not rule:
            return None

        update_dict = data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            if field == "amount" and value is not None:
                setattr(rule, field, quantize(value))
            elif field in ("transaction_type", "frequency") and value is not None:
                setattr(rule, field, value.value if hasattr(value, "value") else str(value))
            else:
                setattr(rule, field, value)

        db.commit()
        db.refresh(rule)
        return rule

    @staticmethod
    def delete(db: Session, user_id: str, rule_id: str) -> bool:
        rule = RecurringRepository.get_by_id(db, user_id, rule_id)
        if not rule:
            return False
        db.delete(rule)
        db.commit()
        return True

    @staticmethod
    def update_last_materialized(db: Session, rule_id: str, last_date: date) -> None:
        db.query(RecurringRule).filter(RecurringRule.id == rule_id).update(
            {"last_materialized_on": last_date},
            synchronize_session=False,
        )
