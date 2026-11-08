from typing import Generator
from fastapi import Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.security import get_current_user_id


def get_current_user(user_id: str = Depends(get_current_user_id)) -> str:
    """Dependency that ensures request has valid user identity context."""
    return user_id
