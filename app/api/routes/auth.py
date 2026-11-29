from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.api.dependencies import get_db, get_current_user
from app.schemas.auth import UserRegister, UserLogin, TokenResponse, TokenRefresh, UserRead
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegister, db: Session = Depends(get_db)):
    """Create a new user account."""
    service = AuthService(db)
    return service.register(payload)


@router.post("/login", response_model=TokenResponse)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    """Authenticate with email and password and receive JWT tokens."""
    service = AuthService(db)
    return service.login(payload)


@router.post("/refresh", response_model=TokenResponse)
def refresh(payload: TokenRefresh, db: Session = Depends(get_db)):
    """Rotate access token using a valid refresh token."""
    service = AuthService(db)
    return service.refresh(payload.refresh_token)


@router.get("/me", response_model=UserRead)
def get_me(user_id: str = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get authenticated user profile details, base currency, and timezone."""
    service = AuthService(db)
    return service.get_me(user_id)
