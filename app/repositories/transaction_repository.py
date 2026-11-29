from datetime import datetime, date, time, timezone
from decimal import Decimal
from typing import List, Optional, Tuple
from sqlalchemy import func, desc, or_
from sqlalchemy.orm import Session, joinedload, Query
from app.db.models import Transaction, Category, User
from app.schemas.transaction import (
    TransactionCreate,
    TransactionUpdate,
    TransactionFilter,
    CategoryCreate,
    CategoryUpdate,
)
from app.domain.money import quantize, safe_ratio, pct


class TransactionRepository:
    @staticmethod
    def countable(
        db: Session,
        user_id: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        category_id: Optional[str] = None,
    ) -> Query:
        """
        Canonical base filter for 'countable' transactions:
        - user_id == user_id
        - status == COMPLETED
        - currency == user.base_currency
        - refunds/reversals count as negative expense
        """
        user = db.query(User).filter(User.id == user_id).first()
        base_currency = user.base_currency if user and user.base_currency else "INR"

        query = db.query(Transaction).filter(
            Transaction.user_id == user_id,
            Transaction.status == "COMPLETED",
            Transaction.currency == base_currency.upper(),
        )

        if start_date:
            start_dt = datetime.combine(start_date, time.min)
            query = query.filter(Transaction.transaction_date >= start_dt)
        if end_date:
            end_dt = datetime.combine(end_date, time.max)
            query = query.filter(Transaction.transaction_date <= end_dt)
        if category_id:
            query = query.filter(Transaction.category_id == category_id)

        return query

    @staticmethod
    def get_by_id(db: Session, user_id: str, transaction_id: str) -> Optional[Transaction]:
        return (
            db.query(Transaction)
            .options(joinedload(Transaction.category))
            .filter(Transaction.id == transaction_id, Transaction.user_id == user_id)
            .first()
        )

    @staticmethod
    def create(db: Session, user_id: str, data: TransactionCreate) -> Transaction:
        # Ensure user exists before inserting
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            user = User(id=user_id, email=f"{user_id}@fintracker.local")
            db.add(user)
            db.flush()

        tx = Transaction(
            user_id=user_id,
            recurring_rule_id=data.recurring_rule_id,
            amount=quantize(data.amount),
            currency=data.currency.upper(),
            transaction_type=data.transaction_type,
            status=data.status,
            source=data.source,
            merchant_name=data.merchant_name,
            category_id=data.category_id,
            notes=data.notes,
            transaction_date=data.transaction_date or datetime.now(timezone.utc),
        )
        db.add(tx)
        db.commit()
        db.refresh(tx)
        return tx

    @staticmethod
    def update(
        db: Session,
        user_id: str,
        transaction_id: str,
        data: TransactionUpdate,
    ) -> Optional[Transaction]:
        tx = TransactionRepository.get_by_id(db, user_id, transaction_id)
        if not tx:
            return None

        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            if field == "amount" and value is not None:
                setattr(tx, field, quantize(value))
            elif field == "currency" and value is not None:
                setattr(tx, field, value.upper())
            else:
                setattr(tx, field, value)

        db.commit()
        db.refresh(tx)
        return tx

    @staticmethod
    def delete(db: Session, user_id: str, transaction_id: str) -> bool:
        tx = TransactionRepository.get_by_id(db, user_id, transaction_id)
        if not tx:
            return False
        db.delete(tx)
        db.commit()
        return True

    @staticmethod
    def bulk_categorize(
        db: Session,
        user_id: str,
        transaction_ids: List[str],
        category_id: str,
    ) -> int:
        count = (
            db.query(Transaction)
            .filter(
                Transaction.user_id == user_id,
                Transaction.id.in_(transaction_ids),
            )
            .update({"category_id": category_id}, synchronize_session=False)
        )
        db.commit()
        return count

    @staticmethod
    def list(
        db: Session,
        user_id: str,
        filters: TransactionFilter,
    ) -> Tuple[List[Transaction], int]:
        query = (
            db.query(Transaction)
            .options(joinedload(Transaction.category))
            .filter(Transaction.user_id == user_id)
        )

        if filters.start_date:
            query = query.filter(Transaction.transaction_date >= filters.start_date)
        if filters.end_date:
            query = query.filter(Transaction.transaction_date <= filters.end_date)
        if filters.category_id:
            query = query.filter(Transaction.category_id == filters.category_id)
        if filters.transaction_type:
            query = query.filter(Transaction.transaction_type == filters.transaction_type)
        if filters.currency:
            query = query.filter(Transaction.currency == filters.currency.upper())
        if filters.status:
            query = query.filter(Transaction.status == filters.status)
        if filters.query:
            pattern = f"%{filters.query}%"
            query = query.filter(
                or_(
                    Transaction.merchant_name.ilike(pattern),
                    Transaction.notes.ilike(pattern),
                )
            )

        total_count = query.count()
        items = (
            query.order_by(desc(Transaction.transaction_date))
            .offset(filters.offset)
            .limit(filters.limit)
            .all()
        )
        return items, total_count

    @staticmethod
    def get_categories(db: Session, user_id: str) -> List[Category]:
        return (
            db.query(Category)
            .filter(
                or_(Category.user_id == user_id, Category.user_id.is_(None)),
                Category.is_archived.is_(False),
            )
            .order_by(Category.name)
            .all()
        )

    @staticmethod
    def create_category(db: Session, user_id: str, data: CategoryCreate) -> Category:
        cat = Category(
            user_id=user_id,
            name=data.name,
            transaction_type=data.transaction_type,
            icon=data.icon,
            color=data.color,
        )
        db.add(cat)
        db.commit()
        db.refresh(cat)
        return cat

    @staticmethod
    def update_category(
        db: Session,
        user_id: str,
        category_id: str,
        data: CategoryUpdate,
    ) -> Optional[Category]:
        cat = (
            db.query(Category)
            .filter(Category.id == category_id, Category.user_id == user_id)
            .first()
        )
        if not cat:
            return None

        update_dict = data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            setattr(cat, field, value)

        db.commit()
        db.refresh(cat)
        return cat
