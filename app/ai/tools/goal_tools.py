from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from app.services.goal_service import GoalService


class GoalTools:
    @staticmethod
    def get_goal_progress(
        db: Session,
        user_id: str,
        goal_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Tool to check computed progress, run-rate projection, and on-track status for a goal."""
        service = GoalService(db)
        if goal_id:
            prog = service.compute_progress(user_id=user_id, goal_id=goal_id)
            return prog.model_dump(mode="json")
        else:
            all_prog = service.list_active_progress(user_id=user_id)
            return {"active_goals": [p.model_dump(mode="json") for p in all_prog]}

    @staticmethod
    def list_goals(
        db: Session,
        user_id: str,
        status: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Tool to list user financial goals."""
        service = GoalService(db)
        goals = service.list_goals(user_id=user_id, status=status)
        return {"goals": [g.model_dump(mode="json") for g in goals]}
