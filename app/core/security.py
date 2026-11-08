from typing import Optional
from fastapi import Header, HTTPException, status


def get_current_user_id(
    authorization: Optional[str] = Header(None),
    x_user_id: Optional[str] = Header(None, alias="X-User-Id"),
) -> str:
    """
    Extracts the authenticated user ID.
    Supports standard Bearer tokens, custom X-User-Id header for development/testing,
    or falls back to a default demo user for frictionless local development.
    """
    # 1. Custom header for dev/tests
    if x_user_id:
        return x_user_id

    # 2. Bearer token (can be extended with JWT validation)
    if authorization and authorization.startswith("Bearer "):
        token = authorization.split(" ", 1)[1].strip()
        if token:
            return token

    # 3. Default demo user for local development
    return "demo-user-1"
