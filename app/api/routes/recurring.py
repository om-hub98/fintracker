from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.api.dependencies import get_db, get_current_user
from app.schemas.recurring import (
    RecurringRuleCreate,
    RecurringRuleUpdate,
    RecurringRuleRead,
    RecurringSuggestion,
    MaterializeResponse,
    UpcomingResponse,
)
from app.services.recurring_service import RecurringService

router = APIRouter(prefix="/recurring", tags=["Recurring Transactions"])


@router.get("", response_model=List[RecurringRuleRead])
def list_recurring_rules(
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """List recurring transaction rules for subscriptions, bills, and recurring income."""
    service = RecurringService(db)
    return service.list_rules(user_id=user_id, is_active=is_active)


@router.post("", response_model=RecurringRuleRead, status_code=status.HTTP_201_CREATED)
def create_recurring_rule(
    payload: RecurringRuleCreate,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Create a new recurring schedule rule."""
    service = RecurringService(db)
    return service.create_rule(user_id=user_id, data=payload)


@router.get("/suggestions", response_model=List[RecurringSuggestion])
def get_recurring_suggestions(
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Retrieve detected recurring transaction patterns that haven't been saved as rules yet."""
    service = RecurringService(db)
    return service.suggest_rules(user_id=user_id)


@router.post("/materialize", response_model=MaterializeResponse)
def materialize_due_transactions(
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Generate due transactions for active rules up to today. Idempotent and safe to run repeatedly."""
    service = RecurringService(db)
    return service.materialize(user_id=user_id)


@router.get("/upcoming", response_model=UpcomingResponse)
def get_upcoming_schedule(
    days: int = Query(30, ge=1, le=365, description="Number of days forward to project"),
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Get upcoming recurring bills and expected income for the next N days."""
    service = RecurringService(db)
    return service.get_upcoming(user_id=user_id, days=days)


@router.get("/{rule_id}", response_model=RecurringRuleRead)
def get_recurring_rule(
    rule_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Get a recurring rule by ID."""
    service = RecurringService(db)
    return service.get_rule(user_id=user_id, rule_id=rule_id)


@router.patch("/{rule_id}", response_model=RecurringRuleRead)
def update_recurring_rule(
    rule_id: str,
    payload: RecurringRuleUpdate,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Update a recurring rule."""
    service = RecurringService(db)
    return service.update_rule(user_id=user_id, rule_id=rule_id, data=payload)


@router.delete("/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_recurring_rule(
    rule_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Delete a recurring rule."""
    service = RecurringService(db)
    service.delete_rule(user_id=user_id, rule_id=rule_id)
    return None
