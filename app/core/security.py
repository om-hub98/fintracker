from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError
from app.core.config import settings
from app.core.errors import AuthenticationError

ph = PasswordHasher()

ALGORITHM = "HS256"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plain text password against an Argon2 hash."""
    if not hashed_password:
        return False
    try:
        return ph.verify(hashed_password, plain_password)
    except (VerifyMismatchError, VerificationError):
        return False


def get_password_hash(password: str) -> str:
    """Generates an Argon2 secure hash for a plain text password."""
    return ph.hash(password)


def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """Encodes a short-lived access JWT."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta if expires_delta else timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire, "type": "access"})
    return jwt.encode(to_encode, settings.APP_SECRET_KEY, algorithm=ALGORITHM)


def create_refresh_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """Encodes a long-lived refresh JWT."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta if expires_delta else timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    )
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, settings.APP_SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> Dict[str, Any]:
    """Decodes and validates a JWT token."""
    try:
        payload = jwt.decode(token, settings.APP_SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise AuthenticationError("Token has expired")
    except jwt.PyJWTError:
        raise AuthenticationError("Invalid token")


def get_current_user_id(
    authorization: Optional[str] = None,
    x_user_id: Optional[str] = None,
) -> str:
    """
    Extracts the authenticated user ID.
    1. Validates Bearer JWT if Authorization header is provided.
    2. Honors X-User-Id header ONLY in development mode (APP_ENV=development).
    3. Rejects unauthenticated requests in non-development environments.
    """
    # 1. Bearer JWT
    if authorization and authorization.startswith("Bearer "):
        token = authorization.split(" ", 1)[1].strip()
        payload = decode_token(token)
        user_id = payload.get("sub")
        if not user_id:
            raise AuthenticationError("Token missing subject identifier")
        return str(user_id)

    # 2. X-User-Id header (dev-only fallback)
    if x_user_id:
        if settings.APP_ENV == "development":
            return x_user_id
        raise AuthenticationError("X-User-Id header is only permitted in development mode")

    # 3. Development demo user fallback if no credentials provided at all
    if settings.APP_ENV == "development":
        return "demo-user-1"

    raise AuthenticationError("Authentication credentials were not provided")
