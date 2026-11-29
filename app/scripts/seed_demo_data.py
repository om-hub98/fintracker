"""
FinTracker Demo Data Seeder (v2)
Populates the database with realistic sample transactions, budgets, goals, and recurring rules.
"""
import sys
from pathlib import Path
from datetime import datetime, timezone, timedelta, date
from decimal import Decimal

# Ensure root directory is in sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.db.init_db import init_db, DEMO_USER_ID
from app.db.session import SessionLocal
from app.db.models import Category, Transaction, Budget, BudgetItem, Goal, GoalContribution, RecurringRule, User
from app.domain.periods import Period
from app.domain.enums import PeriodType, GoalType

SAMPLE_TRANSACTIONS = [
    # Incomes
    {
        "amount": Decimal("85000.00"),
        "currency": "INR",
        "transaction_type": "income",
        "status": "COMPLETED",
        "merchant_name": "Tech Corp Payroll",
        "category_name": "Salary & Income",
        "days_ago": 6,
    },
    {
        "amount": Decimal("15000.00"),
        "currency": "INR",
        "transaction_type": "income",
        "status": "COMPLETED",
        "merchant_name": "Freelance Client Project",
        "category_name": "Salary & Income",
        "days_ago": 3,
    },
    # Groceries
    {
        "amount": Decimal("4250.00"),
        "currency": "INR",
        "transaction_type": "expense",
        "status": "COMPLETED",
        "merchant_name": "Nature's Basket",
        "category_name": "Groceries",
        "days_ago": 5,
    },
    {
        "amount": Decimal("1850.00"),
        "currency": "INR",
        "transaction_type": "expense",
        "status": "COMPLETED",
        "merchant_name": "BigBasket",
        "category_name": "Groceries",
        "days_ago": 2,
    },
    # Shopping
    {
        "amount": Decimal("8999.00"),
        "currency": "INR",
        "transaction_type": "expense",
        "status": "COMPLETED",
        "merchant_name": "Croma Electronics",
        "category_name": "Shopping",
        "days_ago": 4,
    },
    {
        "amount": Decimal("2450.00"),
        "currency": "INR",
        "transaction_type": "expense",
        "status": "COMPLETED",
        "merchant_name": "Amazon India",
        "category_name": "Shopping",
        "days_ago": 1,
    },
    # Dining & Food
    {
        "amount": Decimal("1250.00"),
        "currency": "INR",
        "transaction_type": "expense",
        "status": "COMPLETED",
        "merchant_name": "Swiggy Orders",
        "category_name": "Dining & Food",
        "days_ago": 4,
    },
    {
        "amount": Decimal("3200.00"),
        "currency": "INR",
        "transaction_type": "expense",
        "status": "COMPLETED",
        "merchant_name": "Mainland China Restaurant",
        "category_name": "Dining & Food",
        "days_ago": 2,
    },
    # Subscriptions
    {
        "amount": Decimal("649.00"),
        "currency": "INR",
        "transaction_type": "expense",
        "status": "COMPLETED",
        "merchant_name": "Netflix Premium",
        "category_name": "Subscriptions",
        "days_ago": 6,
    },
    {
        "amount": Decimal("199.00"),
        "currency": "INR",
        "transaction_type": "expense",
        "status": "COMPLETED",
        "merchant_name": "Spotify Family",
        "category_name": "Subscriptions",
        "days_ago": 5,
    },
    # Utilities
    {
        "amount": Decimal("2850.00"),
        "currency": "INR",
        "transaction_type": "expense",
        "status": "COMPLETED",
        "merchant_name": "Electricity Board",
        "category_name": "Utilities & Bills",
        "days_ago": 3,
    },
]


def seed_demo_data():
    print("1. Initializing database and base tables...")
    init_db()

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == DEMO_USER_ID).first()
        if user:
            user.base_currency = "INR"
            user.timezone = "Asia/Kolkata"
            db.commit()

        categories = {c.name: c.id for c in db.query(Category).all()}
        now = datetime.now(timezone.utc)
        today = date.today()

        # Seed sample transactions
        existing_tx_count = db.query(Transaction).filter(Transaction.user_id == DEMO_USER_ID).count()
        if existing_tx_count == 0:
            print(f"2. Seeding {len(SAMPLE_TRANSACTIONS)} sample transactions for '{DEMO_USER_ID}'...")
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
            db.commit()

        # Seed Monthly Budget
        current_month_start = date(today.year, today.month, 1)
        existing_budget = (
            db.query(Budget)
            .filter(Budget.user_id == DEMO_USER_ID, Budget.period_start == current_month_start)
            .first()
        )
        if not existing_budget:
            print(f"3. Seeding monthly budget for {current_month_start}...")
            budget = Budget(
                user_id=DEMO_USER_ID,
                period_start=current_month_start,
                planned_income=Decimal("100000.00"),
                savings_target=Decimal("35000.00"),
                notes="Primary monthly budget plan",
            )
            db.add(budget)
            db.flush()

            budget_items = [
                BudgetItem(budget_id=budget.id, category_id=categories["Groceries"], amount=Decimal("12000.00")),
                BudgetItem(budget_id=budget.id, category_id=categories["Dining & Food"], amount=Decimal("8000.00")),
                BudgetItem(budget_id=budget.id, category_id=categories["Shopping"], amount=Decimal("15000.00")),
                BudgetItem(budget_id=budget.id, category_id=categories["Utilities & Bills"], amount=Decimal("6000.00")),
            ]
            db.add_all(budget_items)
            db.commit()

        # Seed Goals
        existing_goals = db.query(Goal).filter(Goal.user_id == DEMO_USER_ID).count()
        if existing_goals == 0:
            print("4. Seeding financial goals...")
            # Sinking fund
            year_period = Period.for_date(PeriodType.YEARLY, today)
            g1 = Goal(
                user_id=DEMO_USER_ID,
                title="Goa Vacation Fund",
                goal_type=GoalType.SINKING_FUND.value,
                period_type=PeriodType.YEARLY.value,
                start_date=year_period.start,
                end_date=year_period.end,
                target_amount=Decimal("40000.00"),
                notes="Year-end trip fund",
            )
            db.add(g1)
            db.flush()

            # Seed 2 contributions to sinking fund
            db.add_all([
                GoalContribution(goal_id=g1.id, amount=Decimal("15000.00"), contribution_date=today - timedelta(days=20), note="Monthly allocation"),
                GoalContribution(goal_id=g1.id, amount=Decimal("10000.00"), contribution_date=today - timedelta(days=5), note="Bonus addition"),
            ])

            # Spending cap
            month_period = Period.for_date(PeriodType.MONTHLY, today)
            g2 = Goal(
                user_id=DEMO_USER_ID,
                title="Dining Spending Cap",
                goal_type=GoalType.SPENDING_CAP.value,
                period_type=PeriodType.MONTHLY.value,
                category_id=categories["Dining & Food"],
                start_date=month_period.start,
                end_date=month_period.end,
                target_amount=Decimal("10000.00"),
            )
            db.add(g2)
            db.commit()

        # Seed Recurring Rules
        existing_rules = db.query(RecurringRule).filter(RecurringRule.user_id == DEMO_USER_ID).count()
        if existing_rules == 0:
            print("5. Seeding recurring transaction rules...")
            r1 = RecurringRule(
                user_id=DEMO_USER_ID,
                title="Netflix Monthly",
                merchant_name="Netflix",
                transaction_type="expense",
                amount=Decimal("649.00"),
                category_id=categories["Subscriptions"],
                frequency="monthly",
                day_of_period=5,
                start_date=date(today.year, 1, 1),
                is_active=True,
            )
            r2 = RecurringRule(
                user_id=DEMO_USER_ID,
                title="Monthly Salary Payroll",
                merchant_name="Tech Corp",
                transaction_type="income",
                amount=Decimal("85000.00"),
                category_id=categories["Salary & Income"],
                frequency="monthly",
                day_of_period=1,
                start_date=date(today.year, 1, 1),
                is_active=True,
            )
            db.add_all([r1, r2])
            db.commit()

        print("Demo data seeded successfully for FinTracker v2!")
        print("API Documentation available at: http://127.0.0.1:8000/docs")
    except Exception as e:
        db.rollback()
        print(f"Error seeding demo data: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_demo_data()
