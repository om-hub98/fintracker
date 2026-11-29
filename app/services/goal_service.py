from datetime import date
from typing import List, Optional
from sqlalchemy.orm import Session
from app.db.models import Goal, User
from app.domain.periods import Period
from app.domain.enums import GoalType, PeriodType, GoalStatus
from app.repositories.goal_repository import GoalRepository
from app.schemas.goal import (
    GoalCreate,
    GoalUpdate,
    GoalRead,
    GoalProgress,
    GoalContributionCreate,
    GoalContributionRead,
)
from app.services.goal_progress import get_progress_strategy
from app.core.errors import NotFoundError, ValidationError


class GoalService:
    def __init__(self, db: Session):
        self.db = db

    def create_goal(
        self,
        user_id: str,
        data: GoalCreate,
        today: Optional[date] = None,
    ) -> GoalRead:
        if today is None:
            today = date.today()

        if data.start_date and data.end_date:
            start_date = data.start_date
            end_date = data.end_date
        else:
            resolved_period = Period.for_date(data.period_type, today)
            start_date = data.start_date or resolved_period.start
            end_date = data.end_date or resolved_period.end

        goal = GoalRepository.create(
            self.db,
            user_id=user_id,
            data=data,
            start_date=start_date,
            end_date=end_date,
        )
        return self._to_read(goal)

    def get_goal(self, user_id: str, goal_id: str) -> GoalRead:
        goal = GoalRepository.get_by_id(self.db, user_id, goal_id)
        if not goal:
            raise NotFoundError(f"Goal '{goal_id}' not found")
        return self._to_read(goal)

    def list_goals(
        self,
        user_id: str,
        period_type: Optional[str] = None,
        status: Optional[str] = None,
    ) -> List[GoalRead]:
        goals = GoalRepository.list(self.db, user_id, period_type=period_type, status=status)
        return [self._to_read(g) for g in goals]

    def update_goal(self, user_id: str, goal_id: str, data: GoalUpdate) -> GoalRead:
        goal = GoalRepository.update(self.db, user_id, goal_id, data)
        if not goal:
            raise NotFoundError(f"Goal '{goal_id}' not found")
        return self._to_read(goal)

    def delete_goal(self, user_id: str, goal_id: str) -> bool:
        deleted = GoalRepository.delete(self.db, user_id, goal_id)
        if not deleted:
            raise NotFoundError(f"Goal '{goal_id}' not found")
        return True

    def compute_progress(
        self,
        user_id: str,
        goal_id: str,
        today: Optional[date] = None,
    ) -> GoalProgress:
        if today is None:
            today = date.today()

        goal = GoalRepository.get_by_id(self.db, user_id, goal_id)
        if not goal:
            raise NotFoundError(f"Goal '{goal_id}' not found")

        user = self.db.query(User).filter(User.id == user_id).first()
        strategy = get_progress_strategy(goal.goal_type)
        progress = strategy.compute(goal, today, self.db, user)

        # Lifecycle transition check
        if goal.status == GoalStatus.ACTIVE.value and goal.end_date < today:
            if progress.progress_status in ("achieved", "on_track"):
                goal.status = GoalStatus.ACHIEVED.value
            else:
                goal.status = GoalStatus.FAILED.value
            self.db.commit()

            # Auto-create next recurring goal if enabled
            if goal.is_recurring and goal.period_type != PeriodType.CUSTOM.value:
                curr_period = Period(
                    type=PeriodType(goal.period_type),
                    start=goal.start_date,
                    end=goal.end_date,
                )
                next_period = curr_period.next()
                next_exists = (
                    self.db.query(Goal)
                    .filter(
                        Goal.user_id == user_id,
                        Goal.title == goal.title,
                        Goal.start_date == next_period.start,
                    )
                    .first()
                )
                if not next_exists:
                    new_goal = Goal(
                        user_id=user_id,
                        title=goal.title,
                        goal_type=goal.goal_type,
                        period_type=goal.period_type,
                        start_date=next_period.start,
                        end_date=next_period.end,
                        target_amount=goal.target_amount,
                        category_id=goal.category_id,
                        status=GoalStatus.ACTIVE.value,
                        is_recurring=True,
                        notes=goal.notes,
                    )
                    self.db.add(new_goal)
                    self.db.commit()

        return progress

    def list_active_progress(
        self,
        user_id: str,
        today: Optional[date] = None,
    ) -> List[GoalProgress]:
        goals = GoalRepository.list(self.db, user_id, status=GoalStatus.ACTIVE.value)
        return [self.compute_progress(user_id, g.id, today=today) for g in goals]

    def add_contribution(
        self,
        user_id: str,
        goal_id: str,
        data: GoalContributionCreate,
    ) -> GoalContributionRead:
        contrib = GoalRepository.add_contribution(self.db, user_id, goal_id, data)
        return GoalContributionRead.model_validate(contrib)

    def list_contributions(
        self,
        user_id: str,
        goal_id: str,
    ) -> List[GoalContributionRead]:
        items = GoalRepository.list_contributions(self.db, user_id, goal_id)
        return [GoalContributionRead.model_validate(i) for i in items]

    def _to_read(self, goal: Goal) -> GoalRead:
        return GoalRead(
            id=goal.id,
            user_id=goal.user_id,
            title=goal.title,
            goal_type=GoalType(goal.goal_type),
            period_type=PeriodType(goal.period_type),
            start_date=goal.start_date,
            end_date=goal.end_date,
            target_amount=goal.target_amount,
            category_id=goal.category_id,
            category_name=goal.category.name if goal.category else None,
            status=goal.status,
            is_recurring=goal.is_recurring,
            notes=goal.notes,
            created_at=goal.created_at,
            updated_at=goal.updated_at,
        )
