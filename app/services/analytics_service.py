from datetime import date
from typing import Optional, List
from sqlalchemy.orm import Session
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.analytics import SpendingSummary, CategoryBreakdownResponse
from app.db.models import Transaction


class AnalyticsService:
    def __init__(self, db: Session):
        self.db = db

    def get_summary(
        self,
        user_id: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        currency: str = "USD",
    ) -> SpendingSummary:
        return TransactionRepository.get_spending_summary(
            self.db, user_id=user_id, start_date=start_date, end_date=end_date, currency=currency
        )

    def get_category_breakdown(
        self,
        user_id: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        currency: str = "USD",
    ) -> CategoryBreakdownResponse:
        return TransactionRepository.get_category_breakdown(
            self.db, user_id=user_id, start_date=start_date, end_date=end_date, currency=currency
        )

    def get_largest_transactions(
        self,
        user_id: str,
        limit: int = 5,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> List[Transaction]:
        return TransactionRepository.get_largest_transactions(
            self.db, user_id=user_id, limit=limit, start_date=start_date, end_date=end_date
        )
