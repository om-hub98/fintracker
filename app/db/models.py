import uuid
from datetime import datetime, timezone, date
from decimal import Decimal
from sqlalchemy import (
    Column,
    String,
    DateTime,
    Date,
    Numeric,
    ForeignKey,
    Index,
    UniqueConstraint,
    CheckConstraint,
    Boolean,
    Integer,
    Text,
)
from sqlalchemy.orm import relationship
from app.db.session import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=True)
    display_name = Column(String(100), nullable=True)
    base_currency = Column(String(3), nullable=False, default="INR")
    timezone = Column(String(50), nullable=False, default="Asia/Kolkata")
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    transactions = relationship("Transaction", back_populates="user", cascade="all, delete-orphan")
    budgets = relationship("Budget", back_populates="user", cascade="all, delete-orphan")
    goals = relationship("Goal", back_populates="user", cascade="all, delete-orphan")
    recurring_rules = relationship("RecurringRule", back_populates="user", cascade="all, delete-orphan")


class Category(Base):
    __tablename__ = "categories"

    id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(64), ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    transaction_type = Column(String(20), nullable=False, default="expense")  # expense | income
    icon = Column(String(50), nullable=True)
    color = Column(String(20), nullable=True)
    is_archived = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    transactions = relationship("Transaction", back_populates="category")
    budget_items = relationship("BudgetItem", back_populates="category")
    goals = relationship("Goal", back_populates="category")
    recurring_rules = relationship("RecurringRule", back_populates="category")

    __table_args__ = (
        UniqueConstraint("user_id", "name", "transaction_type", name="uq_categories_user_name_type"),
    )


class RecurringRule(Base):
    __tablename__ = "recurring_rules"

    id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(64), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(150), nullable=False)
    merchant_name = Column(String(255), nullable=True)
    transaction_type = Column(String(20), nullable=False, default="expense")  # expense | income
    amount = Column(Numeric(14, 2), nullable=False)
    category_id = Column(String(64), ForeignKey("categories.id", ondelete="SET NULL"), nullable=True, index=True)
    frequency = Column(String(20), nullable=False, default="monthly")  # weekly | monthly | quarterly | yearly
    day_of_period = Column(Integer, nullable=False, default=1)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)
    last_materialized_on = Column(Date, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="recurring_rules")
    category = relationship("Category", back_populates="recurring_rules")
    transactions = relationship("Transaction", back_populates="recurring_rule")

    __table_args__ = (
        UniqueConstraint("user_id", "title", "frequency", name="uq_recurring_rules_user_title_freq"),
    )


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(64), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    recurring_rule_id = Column(String(64), ForeignKey("recurring_rules.id", ondelete="SET NULL"), nullable=True, index=True)

    # Fixed-precision decimal for money
    amount = Column(Numeric(14, 2), nullable=False)
    currency = Column(String(3), nullable=False, default="INR")
    transaction_type = Column(String(20), nullable=False, default="expense")  # expense | income
    status = Column(String(30), nullable=False, default="COMPLETED")  # COMPLETED, PENDING, FAILED, REFUNDED
    source = Column(String(20), nullable=False, default="manual")  # manual | recurring | import
    merchant_name = Column(String(255), nullable=True)
    category_id = Column(String(64), ForeignKey("categories.id", ondelete="SET NULL"), nullable=True, index=True)
    notes = Column(Text, nullable=True)

    transaction_date = Column(DateTime(timezone=True), nullable=False, default=utcnow, index=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="transactions")
    category = relationship("Category", back_populates="transactions")
    recurring_rule = relationship("RecurringRule", back_populates="transactions")

    __table_args__ = (
        Index("ix_transactions_user_date", "user_id", "transaction_date"),
        Index("ix_transactions_user_cat_date", "user_id", "category_id", "transaction_date"),
        UniqueConstraint("recurring_rule_id", "transaction_date", name="uq_transactions_rule_date"),
    )


class Budget(Base):
    __tablename__ = "budgets"

    id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(64), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    period_start = Column(Date, nullable=False)  # First day of month
    planned_income = Column(Numeric(14, 2), nullable=True)
    savings_target = Column(Numeric(14, 2), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="budgets")
    items = relationship("BudgetItem", back_populates="budget", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint("user_id", "period_start", name="uq_budgets_user_period_start"),
    )


class BudgetItem(Base):
    __tablename__ = "budget_items"

    id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    budget_id = Column(String(64), ForeignKey("budgets.id", ondelete="CASCADE"), nullable=False, index=True)
    category_id = Column(String(64), ForeignKey("categories.id", ondelete="CASCADE"), nullable=False, index=True)
    amount = Column(Numeric(14, 2), nullable=False)
    rollover = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    budget = relationship("Budget", back_populates="items")
    category = relationship("Category", back_populates="budget_items")

    __table_args__ = (
        UniqueConstraint("budget_id", "category_id", name="uq_budget_items_budget_category"),
    )


class Goal(Base):
    __tablename__ = "goals"

    id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(64), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(150), nullable=False)
    goal_type = Column(String(30), nullable=False)  # savings_target | spending_cap | income_target | sinking_fund
    period_type = Column(String(20), nullable=False)  # monthly | quarterly | yearly | custom
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    target_amount = Column(Numeric(14, 2), nullable=False)
    category_id = Column(String(64), ForeignKey("categories.id", ondelete="SET NULL"), nullable=True, index=True)
    status = Column(String(20), nullable=False, default="active")  # active | achieved | failed | archived
    is_recurring = Column(Boolean, nullable=False, default=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="goals")
    category = relationship("Category", back_populates="goals")
    contributions = relationship("GoalContribution", back_populates="goal", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("end_date >= start_date", name="ck_goals_end_gte_start"),
        CheckConstraint("target_amount > 0", name="ck_goals_target_gt_zero"),
    )


class GoalContribution(Base):
    __tablename__ = "goal_contributions"

    id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    goal_id = Column(String(64), ForeignKey("goals.id", ondelete="CASCADE"), nullable=False, index=True)
    amount = Column(Numeric(14, 2), nullable=False)
    contribution_date = Column(Date, nullable=False, default=date.today)
    note = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    goal = relationship("Goal", back_populates="contributions")

    __table_args__ = (
        CheckConstraint("amount > 0", name="ck_goal_contributions_amount_gt_zero"),
    )
