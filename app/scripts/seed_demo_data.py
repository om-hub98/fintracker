"""
FinTracker Demo Data Seeder
Populates the database with realistic sample transactions for testing in Swagger UI and the Web Frontend.
"""
import sys
from pathlib import Path

# Ensure root directory is in sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from datetime import datetime, timezone, timedelta
from decimal import Decimal
from app.db.init_db import init_db, DEMO_USER_ID
from app.db.session import SessionLocal
from app.db.models import Category, Transaction

SAMPLE_TRANSACTIONS = [
    # Incomes
    {
        "amount": Decimal("4200.00"),
        "currency": "USD",
        "transaction_type": "income",
        "status": "COMPLETED",
        "merchant_name": "Tech Corp Payroll",
        "category_name": "Salary & Income",
        "days_ago": 6,
    },
    {
        "amount": Decimal("650.00"),
        "currency": "USD",
        "transaction_type": "income",
        "status": "COMPLETED",
        "merchant_name": "Freelance Web Project",
        "category_name": "Salary & Income",
        "days_ago": 3,
    },
    # Groceries
    {
        "amount": Decimal("112.45"),
        "currency": "USD",
        "transaction_type": "expense",
        "status": "COMPLETED",
        "merchant_name": "Whole Foods Market",
        "category_name": "Groceries",
        "days_ago": 5,
    },
    {
        "amount": Decimal("58.20"),
        "currency": "USD",
        "transaction_type": "expense",
        "status": "COMPLETED",
        "merchant_name": "Trader Joe's",
        "category_name": "Groceries",
        "days_ago": 2,
    },
    # Shopping / Electronics
    {
        "amount": Decimal("349.99"),
        "currency": "USD",
        "transaction_type": "expense",
        "status": "COMPLETED",
        "merchant_name": "Best Buy",
        "category_name": "Shopping",
        "days_ago": 4,
    },
    {
        "amount": Decimal("64.50"),
        "currency": "USD",
        "transaction_type": "expense",
        "status": "COMPLETED",
        "merchant_name": "Amazon.com",
        "category_name": "Shopping",
        "days_ago": 1,
    },
    # Dining & Food
    {
        "amount": Decimal("38.75"),
        "currency": "USD",
        "transaction_type": "expense",
        "status": "COMPLETED",
        "merchant_name": "Chipotle Mexican Grill",
        "category_name": "Dining & Food",
        "days_ago": 4,
    },
    {
        "amount": Decimal("72.00"),
        "currency": "USD",
        "transaction_type": "expense",
        "status": "COMPLETED",
        "merchant_name": "Italian Bistro",
        "category_name": "Dining & Food",
        "days_ago": 2,
    },
    {
        "amount": Decimal("6.50"),
        "currency": "USD",
        "transaction_type": "expense",
        "status": "COMPLETED",
        "merchant_name": "Starbucks Coffee",
        "category_name": "Dining & Food",
        "days_ago": 0,
    },
    # Subscriptions
    {
        "amount": Decimal("15.99"),
        "currency": "USD",
        "transaction_type": "expense",
        "status": "COMPLETED",
        "merchant_name": "Netflix Premium",
        "category_name": "Subscriptions",
        "days_ago": 6,
    },
    {
        "amount": Decimal("10.99"),
        "currency": "USD",
        "transaction_type": "expense",
        "status": "COMPLETED",
        "merchant_name": "Spotify Family",
        "category_name": "Subscriptions",
        "days_ago": 5,
    },
    # Utilities
    {
        "amount": Decimal("125.00"),
        "currency": "USD",
        "transaction_type": "expense",
        "status": "COMPLETED",
        "merchant_name": "City Electric & Power",
        "category_name": "Utilities & Bills",
        "days_ago": 3,
    },
    # Entertainment
    {
        "amount": Decimal("45.00"),
        "currency": "USD",
        "transaction_type": "expense",
        "status": "COMPLETED",
        "merchant_name": "AMC Theatres",
        "category_name": "Entertainment",
        "days_ago": 1,
    },
]


def seed_demo_data():
    print("1. Initializing database and base tables...")
    init_db()

    db = SessionLocal()
    try:
        categories = {c.name: c.id for c in db.query(Category).all()}
        now = datetime.now(timezone.utc)
        
        # Check existing count
        existing_count = db.query(Transaction).filter(Transaction.user_id == DEMO_USER_ID).count()
        if existing_count > 0:
            print(f"Database already has {existing_count} transactions for '{DEMO_USER_ID}'. Skipping re-seed.")
            print("To re-seed or add more, delete the database or add transactions via Swagger /api/v1/transactions.")
            return

        print(f"2. Seeding {len(SAMPLE_TRANSACTIONS)} sample transactions for user '{DEMO_USER_ID}'...")
        count = 0
        for item in SAMPLE_TRANSACTIONS:
            cat_id = categories.get(item["category_name"])
            tx_time = now - timedelta(days=item["days_ago"], hours=2)
            tx = Transaction(
                user_id=DEMO_USER_ID,
                amount=item["amount"],
                currency=item["currency"],
                transaction_type=item["transaction_type"],
                status=item["status"],
                merchant_name=item["merchant_name"],
                category_id=cat_id,
                transaction_date=tx_time,
            )
            db.add(tx)
            count += 1
            
        db.commit()
        print(f"Successfully seeded {count} sample transactions!")
        print("\nYou can now open http://127.0.0.1:8000/docs in your browser to test endpoints.")
    except Exception as e:
        db.rollback()
        print(f"Error seeding demo data: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_demo_data()

