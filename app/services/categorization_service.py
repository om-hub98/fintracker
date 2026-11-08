from typing import Optional
from sqlalchemy.orm import Session
from app.db.models import Category

CATEGORY_RULES = {
    "netflix": "Subscriptions",
    "spotify": "Subscriptions",
    "apple": "Subscriptions",
    "amazon": "Shopping",
    "walmart": "Groceries",
    "whole foods": "Groceries",
    "trader joe": "Groceries",
    "target": "Shopping",
    "uber eats": "Dining & Food",
    "doordash": "Dining & Food",
    "starbucks": "Dining & Food",
    "steam": "Entertainment",
    "playstation": "Entertainment",
    "electric": "Utilities & Bills",
    "water": "Utilities & Bills",
    "internet": "Utilities & Bills",
}


class CategorizationService:
    def __init__(self, db: Session):
        self.db = db

    def suggest_category(self, merchant_name: Optional[str], description: Optional[str] = None) -> Optional[Category]:
        text = f"{merchant_name or ''} {description or ''}".lower()
        if not text.strip():
            return None

        for keyword, category_name in CATEGORY_RULES.items():
            if keyword in text:
                cat = self.db.query(Category).filter(Category.name == category_name).first()
                if cat:
                    return cat

        # Default fallback to "Other" or "Shopping"
        return self.db.query(Category).filter(Category.name == "Shopping").first()
