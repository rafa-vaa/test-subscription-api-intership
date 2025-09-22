import pytest
import sys
import os
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app
from src.database import Base, get_db

# Test database URL - use in-memory SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

# Create test engine
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False}
)

# Create test session
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    """Override database dependency for testing"""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

# Override the dependency
app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="function")
def test_db():
    """Create and drop test database for each test"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def client(test_db):
    """Test client with fresh database for each test"""
    with TestClient(app) as test_client:
        yield test_client

@pytest.fixture
def sample_subscription():
    """Sample subscription data for testing"""
    return {
        "email": "test@example.com",
        "name": "Test User",
        "plan": "basic"
    }

@pytest.fixture
def sample_subscription_2():
    """Second sample subscription for testing"""
    return {
        "email": "user2@example.com", 
        "name": "User Two",
        "plan": "premium"
    }
