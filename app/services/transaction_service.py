from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from app.db.models import Transaction, Category
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.transaction import (
    TransactionCreate,
    TransactionUpdate,
    TransactionRead,
    TransactionFilter,
    CategoryCreate,
    CategoryUpdate,
    CategoryRead,
)
from app.core.errors import NotFoundError


class TransactionService:
    def __init__(self, db: Session):
        self.db = db

    def get_transaction(self, user_id: str, transaction_id: str) -> TransactionRead:
        tx = TransactionRepository.get_by_id(self.db, user_id, transaction_id)
        if not tx:
            raise NotFoundError(f"Transaction '{transaction_id}' not found")
        return TransactionRead.model_validate(tx)

    def list_transactions(self, user_id: str, filters: TransactionFilter) -> Tuple[List[TransactionRead], int]:
        items, total = TransactionRepository.list(self.db, user_id, filters)
        return [TransactionRead.model_validate(tx) for tx in items], total

    def create_transaction(self, user_id: str, data: TransactionCreate) -> TransactionRead:
        tx = TransactionRepository.create(self.db, user_id, data)
        return TransactionRead.model_validate(tx)

    def update_transaction(self, user_id: str, transaction_id: str, data: TransactionUpdate) -> TransactionRead:
        tx = TransactionRepository.update(self.db, user_id, transaction_id, data)
        if not tx:
            raise NotFoundError(f"Transaction '{transaction_id}' not found")
        return TransactionRead.model_validate(tx)

    def delete_transaction(self, user_id: str, transaction_id: str) -> bool:
        deleted = TransactionRepository.delete(self.db, user_id, transaction_id)
        if not deleted:
            raise NotFoundError(f"Transaction '{transaction_id}' not found")
        return True

    def bulk_categorize(self, user_id: str, transaction_ids: List[str], category_id: str) -> int:
        return TransactionRepository.bulk_categorize(self.db, user_id, transaction_ids, category_id)

    def list_categories(self, user_id: str) -> List[CategoryRead]:
        cats = TransactionRepository.get_categories(self.db, user_id)
        return [CategoryRead.model_validate(c) for c in cats]

    def create_category(self, user_id: str, data: CategoryCreate) -> CategoryRead:
        cat = TransactionRepository.create_category(self.db, user_id, data)
        return CategoryRead.model_validate(cat)

    def update_category(self, user_id: str, category_id: str, data: CategoryUpdate) -> CategoryRead:
        cat = TransactionRepository.update_category(self.db, user_id, category_id, data)
        if not cat:
            raise NotFoundError(f"Category '{category_id}' not found")
        return CategoryRead.model_validate(cat)
