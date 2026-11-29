from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from app.services.budget_service import BudgetService


class BudgetTools:
    @staticmethod
    def get_budget_status(
        db: Session,
        user_id: str,
        yyyy_mm: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Tool to retrieve budget vs actual spending, warnings, and projected spend."""
        service = BudgetService(db)
        if not yyyy_mm:
            from datetime import date
            today = date.today()
            yyyy_mm = f"{today.year:04d}-{today.month:02d}"

        status_resp = service.get_budget_status(user_id=user_id, yyyy_mm=yyyy_mm)
        return status_resp.model_dump(mode="json")
