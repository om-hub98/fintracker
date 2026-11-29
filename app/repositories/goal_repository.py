from datetime import date
from decimal import Decimal
from typing import Optional, List
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload
from app.db.models import Goal, GoalContribution, Category
from app.schemas.goal import GoalCreate, GoalUpdate, GoalContributionCreate
from app.domain.money import quantize, ZERO
from app.core.errors import NotFoundError, ValidationError


class GoalRepository:
    @staticmethod
    def create(
        db: Session,
        user_id: str,
        data: GoalCreate,
        start_date: date,
        end_date: date,
    ) -> Goal:
        if end_date < start_date:
            raise ValidationError(f"Goal end_date ({end_date}) cannot be before start_date ({start_date})")

        goal = Goal(
            user_id=user_id,
            title=data.title,
            goal_type=data.goal_type.value,
            period_type=data.period_type.value,
            start_date=start_date,
            end_date=end_date,
            target_amount=quantize(data.target_amount),
            category_id=data.category_id,
            status="active",
            is_recurring=data.is_recurring,
            notes=data.notes,
        )
        db.add(goal)
        db.commit()
        db.refresh(goal)
        return goal

    @staticmethod
    def get_by_id(db: Session, user_id: str, goal_id: str) -> Optional[Goal]:
        return (
            db.query(Goal)
            .options(joinedload(Goal.category))
            .filter(Goal.id == goal_id, Goal.user_id == user_id)
            .first()
        )

    @staticmethod
    def list(
        db: Session,
        user_id: str,
        period_type: Optional[str] = None,
        status: Optional[str] = None,
    ) -> List[Goal]:
        query = (
            db.query(Goal)
            .options(joinedload(Goal.category))
            .filter(Goal.user_id == user_id)
        )
        if period_type:
            query = query.filter(Goal.period_type == period_type)
        if status:
            query = query.filter(Goal.status == status)

        return query.order_by(Goal.end_date.asc()).all()

    @staticmethod
    def update(
        db: Session,
        user_id: str,
        goal_id: str,
        data: GoalUpdate,
    ) -> Optional[Goal]:
        goal = GoalRepository.get_by_id(db, user_id, goal_id)
        if not goal:
            return None

        update_dict = data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            if field == "target_amount" and value is not None:
                setattr(goal, field, quantize(value))
            elif field == "status" and value is not None:
                setattr(goal, field, value.value if hasattr(value, "value") else str(value))
            else:
                setattr(goal, field, value)

        db.commit()
        db.refresh(goal)
        return goal

    @staticmethod
    def delete(db: Session, user_id: str, goal_id: str) -> bool:
        goal = GoalRepository.get_by_id(db, user_id, goal_id)
        if not goal:
            return False
        db.delete(goal)
        db.commit()
        return True

    @staticmethod
    def add_contribution(
        db: Session,
        user_id: str,
        goal_id: str,
        data: GoalContributionCreate,
    ) -> GoalContribution:
        goal = GoalRepository.get_by_id(db, user_id, goal_id)
        if not goal:
            raise NotFoundError(f"Goal '{goal_id}' not found")

        if goal.goal_type != "sinking_fund":
            raise ValidationError("Contributions are only permitted for 'sinking_fund' goals")

        contrib = GoalContribution(
            goal_id=goal.id,
            amount=quantize(data.amount),
            contribution_date=data.contribution_date or date.today(),
            note=data.note,
        )
        db.add(contrib)
        db.commit()
        db.refresh(contrib)
        return contrib

    @staticmethod
    def list_contributions(
        db: Session,
        user_id: str,
        goal_id: str,
    ) -> List[GoalContribution]:
        goal = GoalRepository.get_by_id(db, user_id, goal_id)
        if not goal:
            raise NotFoundError(f"Goal '{goal_id}' not found")

        return (
            db.query(GoalContribution)
            .filter(GoalContribution.goal_id == goal_id)
            .order_by(GoalContribution.contribution_date.desc())
            .all()
        )

    @staticmethod
    def get_contributions_total(db: Session, goal_id: str) -> Decimal:
        res = (
            db.query(func.coalesce(func.sum(GoalContribution.amount), 0))
            .filter(GoalContribution.goal_id == goal_id)
            .scalar()
        )
        return quantize(res or ZERO)
