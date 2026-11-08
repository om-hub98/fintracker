from datetime import date
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.transaction import TransactionFilter


class TransactionTools:
    @staticmethod
    def list_transactions(
        db: Session,
        user_id: str,
        limit: int = 10,
        transaction_type: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Read-only tool: Returns recent transactions for the user."""
        filters = TransactionFilter(limit=min(limit, 20), transaction_type=transaction_type)
        items, count = TransactionRepository.list(db, user_id, filters)
        return {
            "total_count": count,
            "items": [
                {
                    "id": tx.id,
                    "amount": str(tx.amount),
                    "currency": tx.currency,
                    "merchant": tx.merchant_name,
                    "category": tx.category.name if tx.category else "Uncategorized",
                    "date": tx.transaction_date.isoformat(),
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
        items = TransactionRepository.get_largest_transactions(
            db, user_id=user_id, limit=min(limit, 10), start_date=start_date, end_date=end_date
        )
        return {
            "count": len(items),
            "transactions": [
                {
                    "amount": str(tx.amount),
                    "currency": tx.currency,
                    "merchant": tx.merchant_name,
                    "category": tx.category.name if tx.category else "Uncategorized",
                    "date": tx.transaction_date.isoformat(),
                }
                for tx in items
            ],
        }
