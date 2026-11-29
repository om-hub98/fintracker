import sys
from pathlib import Path
from unittest.mock import AsyncMock, patch

# Ensure root directory is in sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pytest
from decimal import Decimal
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.db.session import Base, get_db
from app.db.models import User, Category, Transaction
from app.api.dependencies import get_current_user
from app.core.security import get_current_user_id

# In-memory SQLite engine for tests
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session():
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    # Seed baseline users & categories
    demo_user = User(id="demo-user-1", email="demo@fintracker.local", base_currency="USD", timezone="Asia/Kolkata")
    user = User(id="test-user-1", email="test@fintracker.local", base_currency="USD", timezone="Asia/Kolkata")
    other_user = User(id="test-user-2", email="other@fintracker.local", base_currency="USD", timezone="Asia/Kolkata")
    cat1 = Category(id="cat-shopping", name="Shopping", transaction_type="expense")
    cat2 = Category(id="cat-groceries", name="Groceries", transaction_type="expense")
    cat3 = Category(id="cat-income", name="Salary", transaction_type="income")

    session.add_all([demo_user, user, other_user, cat1, cat2, cat3])
    session.commit()

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
