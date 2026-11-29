from sqlalchemy.orm import Session
from app.db.models import User
from app.schemas.auth import UserRegister, UserLogin, TokenResponse, UserRead
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_token,
)
from app.core.config import settings
from app.core.errors import ConflictError, AuthenticationError, NotFoundError


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def register(self, payload: UserRegister) -> UserRead:
        existing = self.db.query(User).filter(User.email == payload.email).first()
        if existing:
            raise ConflictError(f"User with email '{payload.email}' already exists")

        user = User(
            email=payload.email,
            password_hash=get_password_hash(payload.password),
            display_name=payload.display_name,
            base_currency=payload.base_currency.upper(),
            timezone=payload.timezone,
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return UserRead.model_validate(user)

    def login(self, payload: UserLogin) -> TokenResponse:
        user = self.db.query(User).filter(User.email == payload.email).first()
        if not user or not user.password_hash or not verify_password(payload.password, user.password_hash):
            raise AuthenticationError("Invalid email or password")

        access_token = create_access_token(data={"sub": user.id, "email": user.email})
        refresh_token = create_refresh_token(data={"sub": user.id})
        expires_in = settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=expires_in,
        )

    def refresh(self, refresh_token: str) -> TokenResponse:
        payload = decode_token(refresh_token)
        if payload.get("type") != "refresh":
            raise AuthenticationError("Invalid token type; refresh token required")

        user_id = payload.get("sub")
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundError("User not found")

        access_token = create_access_token(data={"sub": user.id, "email": user.email})
        new_refresh = create_refresh_token(data={"sub": user.id})
        expires_in = settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60

        return TokenResponse(
            access_token=access_token,
            refresh_token=new_refresh,
            token_type="bearer",
            expires_in=expires_in,
        )

    def get_me(self, user_id: str) -> UserRead:
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundError("User not found")
        return UserRead.model_validate(user)
