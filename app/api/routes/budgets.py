from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.api.dependencies import get_db, get_current_user
from app.schemas.budget import BudgetCreateOrUpdate, BudgetRead, BudgetStatusResponse
from app.services.budget_service import BudgetService

router = APIRouter(prefix="/budgets", tags=["Budgets"])


@router.get("/{yyyy_mm}", response_model=BudgetRead)
def get_budget(
    yyyy_mm: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Retrieve planned budget and items for a specific month (format YYYY-MM)."""
    service = BudgetService(db)
    return service.get_budget(user_id=user_id, yyyy_mm=yyyy_mm)


@router.put("/{yyyy_mm}", response_model=BudgetRead)
def save_budget(
    yyyy_mm: str,
    payload: BudgetCreateOrUpdate,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Create or replace a monthly budget with items (idempotent)."""
    service = BudgetService(db)
    return service.save_budget(user_id=user_id, yyyy_mm=yyyy_mm, payload=payload)


@router.post("/{yyyy_mm}/copy-from/{source_yyyy_mm}", response_model=BudgetRead)
def copy_budget(
    yyyy_mm: str,
    source_yyyy_mm: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Clone a previous month's budget items into target month."""
    service = BudgetService(db)
    return service.copy_from(user_id=user_id, target_yyyy_mm=yyyy_mm, source_yyyy_mm=source_yyyy_mm)


@router.get("/{yyyy_mm}/status", response_model=BudgetStatusResponse)
def get_budget_status(
    yyyy_mm: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Get budget vs actual performance, projections, and alert statuses."""
    service = BudgetService(db)
    return service.get_budget_status(user_id=user_id, yyyy_mm=yyyy_mm)


@router.delete("/{yyyy_mm}", status_code=status.HTTP_204_NO_CONTENT)
def delete_budget(
    yyyy_mm: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Delete a monthly budget and all its associated items."""
    service = BudgetService(db)
    service.delete_budget(user_id=user_id, yyyy_mm=yyyy_mm)
    return None
