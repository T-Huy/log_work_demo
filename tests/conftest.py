import os
import sys

# Set DATABASE_URL to SQLite in-memory database for testing
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///:memory:"

# Ensure the root project directory is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.config.database_config import Base, get_db_session

@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    # Use the test engine
    from src.config.database_config import engine
    
    # Create all tables in the SQLite database
    Base.metadata.create_all(bind=engine)
    
    yield
    
    # Drop all tables after the test suite completes
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def db_session():
    # Provide a clean db session for each test
    with get_db_session() as db:
        yield db
        # Rollback is handled by contextmanager but let's clear data in teardown if needed
        # Since it's in-memory, we can just let it be, or clean tables between tests
        db.query(Base.metadata.tables["users"]).delete()
