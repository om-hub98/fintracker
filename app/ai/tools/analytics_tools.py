from datetime import date
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from app.repositories.transaction_repository import TransactionRepository


class AnalyticsTools:
    @staticmethod
    def get_spending_summary(
        db: Session,
        user_id: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        currency: str = "USD",
    ) -> Dict[str, Any]:
        """Read-only tool: Returns total expenses and income calculated by backend database."""
        summary = TransactionRepository.get_spending_summary(
            db, user_id=user_id, start_date=start_date, end_date=end_date, currency=currency
        )
        return {
            "start_date": str(summary.start_date) if summary.start_date else None,
            "end_date": str(summary.end_date) if summary.end_date else None,
            "currency": summary.currency,
            "total_expenses": str(summary.total_expenses),
            "total_income": str(summary.total_income),
            "transaction_count": summary.transaction_count,
        }

    @staticmethod
    def get_category_breakdown(
        db: Session,
        user_id: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        currency: str = "USD",
    ) -> Dict[str, Any]:
        """Read-only tool: Returns category totals and percentages."""
        breakdown = TransactionRepository.get_category_breakdown(
            db, user_id=user_id, start_date=start_date, end_date=end_date, currency=currency
        )
        return {
            "currency": breakdown.currency,
            "total_expenses": str(breakdown.total_expenses),
            "categories": [
                {
                    "category": item.category_name,
                    "total_amount": str(item.total_amount),
                    "percentage": item.percentage,
                    "count": item.transaction_count,
                }
                for item in breakdown.categories
            ],
        }
