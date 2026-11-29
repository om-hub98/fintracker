from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6, description="User password")
    display_name: Optional[str] = Field(None, max_length=100)
    base_currency: str = Field("INR", max_length=3)
    timezone: str = Field("Asia/Kolkata", max_length=50)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # in seconds


class TokenRefresh(BaseModel):
    refresh_token: str


class UserRead(BaseModel):
    id: str
    email: str
    display_name: Optional[str] = None
    base_currency: str
    timezone: str
    created_at: datetime

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    display_name: Optional[str] = None
    base_currency: Optional[str] = None
    timezone: Optional[str] = None
