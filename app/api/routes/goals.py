from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.api.dependencies import get_db, get_current_user
from app.schemas.goal import (
    GoalCreate,
    GoalUpdate,
    GoalRead,
    GoalProgress,
    GoalContributionCreate,
    GoalContributionRead,
)
from app.services.goal_service import GoalService

router = APIRouter(prefix="/goals", tags=["Goals"])


@router.get("", response_model=List[GoalRead])
def list_goals(
    period_type: Optional[str] = Query(None, description="monthly, quarterly, yearly, custom"),
    status: Optional[str] = Query(None, description="active, achieved, failed, archived"),
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """List financial goals with optional filters."""
    service = GoalService(db)
    return service.list_goals(user_id=user_id, period_type=period_type, status=status)


@router.post("", response_model=GoalRead, status_code=status.HTTP_201_CREATED)
def create_goal(
    payload: GoalCreate,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Create a new savings target, spending cap, income target, or sinking fund goal."""
    service = GoalService(db)
    return service.create_goal(user_id=user_id, data=payload)


@router.get("/progress", response_model=List[GoalProgress])
def list_goals_progress(
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Get computed progress, run-rate projections, and health status for all active goals."""
    service = GoalService(db)
    return service.list_active_progress(user_id=user_id)


@router.get("/{goal_id}", response_model=GoalRead)
def get_goal(
    goal_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Get goal details by ID."""
    service = GoalService(db)
    return service.get_goal(user_id=user_id, goal_id=goal_id)


@router.patch("/{goal_id}", response_model=GoalRead)
def update_goal(
    goal_id: str,
    payload: GoalUpdate,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Update goal properties or status."""
    service = GoalService(db)
    return service.update_goal(user_id=user_id, goal_id=goal_id, data=payload)


@router.delete("/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_goal(
    goal_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Delete a goal."""
    service = GoalService(db)
    service.delete_goal(user_id=user_id, goal_id=goal_id)
    return None


@router.get("/{goal_id}/progress", response_model=GoalProgress)
def get_goal_progress(
    goal_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Compute live progress, projection, and on-track status for a specific goal."""
    service = GoalService(db)
    return service.compute_progress(user_id=user_id, goal_id=goal_id)


@router.post("/{goal_id}/contributions", response_model=GoalContributionRead, status_code=status.HTTP_201_CREATED)
def add_goal_contribution(
    goal_id: str,
    payload: GoalContributionCreate,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Add a deposit/contribution to a sinking fund goal."""
    service = GoalService(db)
    return service.add_contribution(user_id=user_id, goal_id=goal_id, data=payload)


@router.get("/{goal_id}/contributions", response_model=List[GoalContributionRead])
def list_goal_contributions(
    goal_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """List historical contributions for a sinking fund goal."""
    service = GoalService(db)
    return service.list_contributions(user_id=user_id, goal_id=goal_id)
