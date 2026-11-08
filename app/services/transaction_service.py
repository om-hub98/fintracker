from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from app.db.models import Transaction, Category
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.transaction import TransactionCreate, TransactionFilter, CategoryRead


class TransactionService:
    def __init__(self, db: Session):
        self.db = db

    def get_transaction(self, transaction_id: str, user_id: str) -> Optional[Transaction]:
        return TransactionRepository.get_by_id(self.db, transaction_id, user_id)

    def list_transactions(self, user_id: str, filters: TransactionFilter) -> Tuple[List[Transaction], int]:
        return TransactionRepository.list(self.db, user_id, filters)

    def create_transaction(self, data: TransactionCreate, user_id: str) -> Transaction:
        return TransactionRepository.create(self.db, data, user_id)

    def list_categories(self) -> List[Category]:
        return self.db.query(Category).order_by(Category.name).all()
