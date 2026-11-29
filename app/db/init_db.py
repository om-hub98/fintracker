from sqlalchemy.orm import Session
from app.db.session import engine, Base, SessionLocal
from app.db.models import Category, User
from app.core.logging import logger
from app.core.config import settings

DEFAULT_CATEGORIES = [
    {"name": "Shopping", "transaction_type": "expense", "icon": "shopping-bag", "color": "#E53E3E"},
    {"name": "Groceries", "transaction_type": "expense", "icon": "shopping-cart", "color": "#38A169"},
    {"name": "Subscriptions", "transaction_type": "expense", "icon": "repeat", "color": "#805AD5"},
    {"name": "Entertainment", "transaction_type": "expense", "icon": "film", "color": "#DD6B20"},
    {"name": "Dining & Food", "transaction_type": "expense", "icon": "coffee", "color": "#D69E2E"},
    {"name": "Utilities & Bills", "transaction_type": "expense", "icon": "zap", "color": "#3182CE"},
    {"name": "Salary & Income", "transaction_type": "income", "icon": "dollar-sign", "color": "#2B6CB0"},
    {"name": "Other", "transaction_type": "expense", "icon": "more-horizontal", "color": "#718096"},
]

DEMO_USER_ID = "demo-user-1"
DEMO_USER_EMAIL = "demo@fintracker.local"


def init_db(db: Session = None) -> None:
    """Initializes tables and seeds default records."""
    Base.metadata.create_all(bind=engine)

    own_session = False
    if db is None:
        db = SessionLocal()
        own_session = True

    try:
        # Seed demo user
        demo_user = db.query(User).filter(User.id == DEMO_USER_ID).first()
        if not demo_user:
            demo_user = User(
                id=DEMO_USER_ID,
                email=DEMO_USER_EMAIL,
                display_name="Demo User",
                base_currency=settings.DEFAULT_CURRENCY,
                timezone=settings.DEFAULT_TIMEZONE,
            )
            db.add(demo_user)
            logger.info("Seeded demo user: %s (%s)", DEMO_USER_ID, DEMO_USER_EMAIL)

        # Seed default system categories (user_id=None)
        for cat_data in DEFAULT_CATEGORIES:
            existing = (
                db.query(Category)
                .filter(
                    Category.user_id.is_(None),
                    Category.name == cat_data["name"],
                    Category.transaction_type == cat_data["transaction_type"],
                )
                .first()
            )
            if not existing:
                cat = Category(
                    user_id=None,
                    name=cat_data["name"],
                    transaction_type=cat_data["transaction_type"],
                    icon=cat_data.get("icon"),
                    color=cat_data.get("color"),
                )
                db.add(cat)

        db.commit()
    except Exception as e:
        db.rollback()
        logger.error("Error initializing/seeding database: %s", e)
        raise
    finally:
        if own_session:
            db.close()
