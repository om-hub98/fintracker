from typing import Type, TypeVar, Optional, List
from sqlalchemy.orm import Session, Query

T = TypeVar("T")


class BaseRepository:
    """Base repository providing user-scoped query helpers."""

    @staticmethod
    def user_query(db: Session, model: Type[T], user_id: str) -> Query:
        """Returns a query strictly scoped to the given user_id."""
        return db.query(model).filter(model.user_id == user_id)
