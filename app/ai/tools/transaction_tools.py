from datetime import date
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from app.services.transaction_service import TransactionService
from app.services.analytics_service import AnalyticsService
from app.schemas.transaction import TransactionFilter


class TransactionTools:
    @staticmethod
    def list_transactions(
        db: Session,
        user_id: str,
        limit: int = 10,
        transaction_type: Optional[str] = None,
        query: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Read-only tool: Returns recent transactions for the user."""
        service = TransactionService(db)
        filters = TransactionFilter(limit=min(limit, 20), transaction_type=transaction_type, query=query)
        items, count = service.list_transactions(user_id=user_id, filters=filters)
        return {
            "total_count": count,
            "items": [
                {
                    "id": tx.id,
                    "amount": str(tx.amount),
                    "currency": tx.currency,
                    "merchant": tx.merchant_name,
                    "category": tx.category.name if tx.category else "Uncategorized",
                    "date": tx.transaction_date.isoformat() if tx.transaction_date else None,
                    "type": tx.transaction_type,
                }
                for tx in items
            ],
        }

    @staticmethod
    def get_largest_transactions(
        db: Session,
        user_id: str,
        limit: int = 5,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> Dict[str, Any]:
        """Read-only tool: Returns the largest expenses for the user."""
        service = AnalyticsService(db)
        items = service.get_largest_transactions(
            user_id=user_id,
            limit=min(limit, 10),
            start_date=start_date,
            end_date=end_date,
        )
        return {
            "count": len(items),
            "transactions": [
                {
                    "amount": str(tx.amount),
                    "currency": tx.currency,
                    "merchant": tx.merchant_name,
                    "category": tx.category.name if tx.category else "Uncategorized",
                    "date": tx.transaction_date.isoformat() if tx.transaction_date else None,
                }
                for tx in items
            ],
        }
