from typing import Generator, Optional
from fastapi import Depends, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models import User
from app.core.security import get_current_user_id
from app.core.errors import NotFoundError

security_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    auth_creds: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
    authorization: Optional[str] = Header(None),
    x_user_id: Optional[str] = Header(None, alias="X-User-Id"),
) -> str:
    """Dependency that extracts and validates the authenticated user ID."""
    token_str = None
    if auth_creds:
        token_str = f"Bearer {auth_creds.credentials}"
    elif authorization:
        token_str = authorization

    return get_current_user_id(authorization=token_str, x_user_id=x_user_id)


def get_current_user_record(
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
) -> User:
    """Dependency that returns the current User database record."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        # In dev mode, auto-provision user record if not present
        from app.core.config import settings
        if settings.APP_ENV == "development":
            user = User(
                id=user_id,
                email=f"{user_id}@fintracker.local",
                display_name=user_id,
                base_currency=settings.DEFAULT_CURRENCY,
                timezone=settings.DEFAULT_TIMEZONE,
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        else:
            raise NotFoundError(f"User '{user_id}' not found")
    return user
