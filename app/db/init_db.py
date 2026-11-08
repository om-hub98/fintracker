from sqlalchemy.orm import Session
from app.db.session import engine, Base
from app.db.models import Category, User
from app.core.logging import logger

DEFAULT_CATEGORIES = [
    {"name": "Shopping", "transaction_type": "expense"},
    {"name": "Groceries", "transaction_type": "expense"},
    {"name": "Subscriptions", "transaction_type": "expense"},
    {"name": "Entertainment", "transaction_type": "expense"},
    {"name": "Dining & Food", "transaction_type": "expense"},
    {"name": "Utilities & Bills", "transaction_type": "expense"},
    {"name": "Salary & Income", "transaction_type": "income"},
    {"name": "Other", "transaction_type": "expense"},
]

DEMO_USER_ID = "demo-user-1"
DEMO_USER_EMAIL = "demo@fintracker.local"


def init_db(db: Session = None) -> None:
    """Initializes tables and seeds default records if empty."""
    Base.metadata.create_all(bind=engine)

    from app.db.session import SessionLocal
    own_session = False
    if db is None:
        db = SessionLocal()
        own_session = True

    try:
        # Seed demo user
        demo_user = db.query(User).filter(User.id == DEMO_USER_ID).first()
        if not demo_user:
            demo_user = User(id=DEMO_USER_ID, email=DEMO_USER_EMAIL)
            db.add(demo_user)
            logger.info("Seeded demo user: %s (%s)", DEMO_USER_ID, DEMO_USER_EMAIL)

        # Seed categories
        for cat_data in DEFAULT_CATEGORIES:
            existing = db.query(Category).filter(Category.name == cat_data["name"]).first()
            if not existing:
                cat = Category(name=cat_data["name"], transaction_type=cat_data["transaction_type"])
                db.add(cat)
        
        db.commit()
    except Exception as e:
        db.rollback()
        logger.error("Error initializing/seeding database: %s", e)
        raise
    finally:
        if own_session:
            db.close()
