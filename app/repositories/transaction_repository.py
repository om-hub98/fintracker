from datetime import datetime, date, time, timezone
from decimal import Decimal
from typing import List, Optional, Tuple
from sqlalchemy import func, desc
from sqlalchemy.orm import Session, joinedload
from app.db.models import Transaction, Category, User
from app.schemas.transaction import TransactionCreate, TransactionFilter
from app.schemas.analytics import SpendingSummary, CategoryBreakdownItem, CategoryBreakdownResponse


class TransactionRepository:
    @staticmethod
    def get_by_id(db: Session, transaction_id: str, user_id: str) -> Optional[Transaction]:
        return (
            db.query(Transaction)
            .options(joinedload(Transaction.category))
            .filter(Transaction.id == transaction_id, Transaction.user_id == user_id)
            .first()
        )

    @staticmethod
    def get_by_paypal_capture_id(db: Session, capture_id: str) -> Optional[Transaction]:
        return db.query(Transaction).filter(Transaction.paypal_capture_id == capture_id).first()

    @staticmethod
    def create(db: Session, data: TransactionCreate, user_id: str) -> Transaction:
        # Ensure user exists before inserting
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            user = User(id=user_id, email=f"{user_id}@fintracker.local")
            db.add(user)
            db.flush()

        tx = Transaction(
            user_id=user_id,
            paypal_order_id=data.paypal_order_id,
            paypal_capture_id=data.paypal_capture_id,
            amount=data.amount,
            currency=data.currency.upper(),
            transaction_type=data.transaction_type,
            status=data.status,
            merchant_name=data.merchant_name,
            category_id=data.category_id,
            transaction_date=data.transaction_date or datetime.now(timezone.utc),
        )
        db.add(tx)
        db.commit()
        db.refresh(tx)
        return tx

    @staticmethod
    def list(db: Session, user_id: str, filters: TransactionFilter) -> Tuple[List[Transaction], int]:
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

        total_count = query.count()
        items = (
            query.order_by(desc(Transaction.transaction_date))
            .offset(filters.offset)
            .limit(filters.limit)
            .all()
        )
        return items, total_count

    @staticmethod
    def get_spending_summary(
        db: Session,
        user_id: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        currency: str = "USD",
    ) -> SpendingSummary:
        query = db.query(Transaction).filter(
            Transaction.user_id == user_id,
            Transaction.currency == currency.upper(),
            Transaction.status == "COMPLETED",
        )

        if start_date:
            start_dt = datetime.combine(start_date, time.min)
            query = query.filter(Transaction.transaction_date >= start_dt)
        if end_date:
            end_dt = datetime.combine(end_date, time.max)
            query = query.filter(Transaction.transaction_date <= end_dt)

        transactions = query.all()

        total_expenses = Decimal("0.00")
        total_income = Decimal("0.00")
        for tx in transactions:
            if tx.transaction_type == "expense":
                total_expenses += Decimal(str(tx.amount))
            elif tx.transaction_type == "income":
                total_income += Decimal(str(tx.amount))

        return SpendingSummary(
            start_date=start_date,
            end_date=end_date,
            currency=currency.upper(),
            total_expenses=total_expenses,
            total_income=total_income,
            transaction_count=len(transactions),
        )

    @staticmethod
    def get_category_breakdown(
        db: Session,
        user_id: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        currency: str = "USD",
    ) -> CategoryBreakdownResponse:
        query = (
            db.query(
                Category.id.label("category_id"),
                Category.name.label("category_name"),
                func.coalesce(func.sum(Transaction.amount), 0).label("total_amount"),
                func.count(Transaction.id).label("tx_count"),
            )
            .join(Category, Transaction.category_id == Category.id, isouter=True)
            .filter(
                Transaction.user_id == user_id,
                Transaction.currency == currency.upper(),
                Transaction.transaction_type == "expense",
                Transaction.status == "COMPLETED",
            )
        )

        if start_date:
            start_dt = datetime.combine(start_date, time.min)
            query = query.filter(Transaction.transaction_date >= start_dt)
        if end_date:
            end_dt = datetime.combine(end_date, time.max)
            query = query.filter(Transaction.transaction_date <= end_dt)

        grouped = (
            query.group_by(Category.id, Category.name)
            .order_by(desc("total_amount"))
            .all()
        )

        total_expenses = sum((Decimal(str(row.total_amount)) for row in grouped), Decimal("0.00"))

        items: List[CategoryBreakdownItem] = []
        for row in grouped:
            cat_total = Decimal(str(row.total_amount))
            pct = float((cat_total / total_expenses * 100)) if total_expenses > Decimal("0.00") else 0.0
            items.append(
                CategoryBreakdownItem(
                    category_id=row.category_id,
                    category_name=row.category_name or "Uncategorized",
                    total_amount=cat_total,
                    percentage=round(pct, 2),
                    transaction_count=row.tx_count,
                )
            )

        return CategoryBreakdownResponse(
            start_date=start_date,
            end_date=end_date,
            currency=currency.upper(),
            total_expenses=total_expenses,
            categories=items,
        )

    @staticmethod
    def get_largest_transactions(
        db: Session,
        user_id: str,
        limit: int = 5,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> List[Transaction]:
        query = (
            db.query(Transaction)
            .options(joinedload(Transaction.category))
            .filter(
                Transaction.user_id == user_id,
                Transaction.transaction_type == "expense",
                Transaction.status == "COMPLETED",
            )
        )
        if start_date:
            start_dt = datetime.combine(start_date, time.min)
            query = query.filter(Transaction.transaction_date >= start_dt)
        if end_date:
            end_dt = datetime.combine(end_date, time.max)
            query = query.filter(Transaction.transaction_date <= end_dt)

        return query.order_by(desc(Transaction.amount)).limit(limit).all()
