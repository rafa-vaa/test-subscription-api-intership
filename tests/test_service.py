import pytest
import sys
import os
from sqlalchemy.orm import Session

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.service import SubscriptionService
from src.models import SubscriptionCreate, PlanType
from src.database import SubscriptionRepository
from fastapi import HTTPException

class TestSubscriptionService:
    """Test suite for subscription service business logic"""

    def test_create_subscription_success(self, test_db):
        """Test successful subscription creation in service layer"""
        from tests.conftest import TestingSessionLocal
        
        db = TestingSessionLocal()
        service = SubscriptionService(db)
        
        subscription_data = SubscriptionCreate(
            email="service@example.com",
            name="Service User",
            plan=PlanType.BASIC
        )
        
        result = service.create_subscription(subscription_data)
        
        assert result.email == "service@example.com"
        assert result.name == "Service User"
        assert result.plan == PlanType.BASIC
        assert result.is_active is True
        assert result.id is not None
        
        db.close()

    def test_create_subscription_duplicate_email(self, test_db):
        """Test duplicate email handling in service layer"""
        from tests.conftest import TestingSessionLocal
        
        db = TestingSessionLocal()
        service = SubscriptionService(db)
        
        subscription_data = SubscriptionCreate(
            email="duplicate@example.com",
            name="First User",
            plan=PlanType.BASIC
        )
        
        # Create first subscription
        service.create_subscription(subscription_data)
        
        # Try to create duplicate
        duplicate_data = SubscriptionCreate(
            email="duplicate@example.com",
            name="Second User", 
            plan=PlanType.PREMIUM
        )
        
        with pytest.raises(HTTPException) as exc_info:
            service.create_subscription(duplicate_data)
        
        assert exc_info.value.status_code == 409
        assert "already registered" in str(exc_info.value.detail)
        
        db.close()

    def test_get_subscription_by_id_success(self, test_db):
        """Test getting subscription by ID in service layer"""
        from tests.conftest import TestingSessionLocal
        
        db = TestingSessionLocal()
        service = SubscriptionService(db)
        
        # Create subscription
        subscription_data = SubscriptionCreate(
            email="getbyid@example.com",
            name="Get By ID User",
            plan=PlanType.PREMIUM
        )
        created = service.create_subscription(subscription_data)
        
        # Get by ID
        result = service.get_subscription_by_id(created.id)
        
        assert result.id == created.id
        assert result.email == "getbyid@example.com"
        
        db.close()

    def test_get_subscription_by_id_not_found(self, test_db):
        """Test getting non-existent subscription by ID"""
        from tests.conftest import TestingSessionLocal
        
        db = TestingSessionLocal()
        service = SubscriptionService(db)
        
        with pytest.raises(HTTPException) as exc_info:
            service.get_subscription_by_id(999)
        
        assert exc_info.value.status_code == 404
        assert "not found" in str(exc_info.value.detail)
        
        db.close()

    def test_get_all_subscriptions_empty(self, test_db):
        """Test getting all subscriptions when none exist"""
        from tests.conftest import TestingSessionLocal
        
        db = TestingSessionLocal()
        service = SubscriptionService(db)
        
        result = service.get_all_subscriptions()
        assert isinstance(result, list)
        assert len(result) == 0
        
        db.close()

    def test_get_all_subscriptions_with_data(self, test_db):
        """Test getting all subscriptions with data"""
        from tests.conftest import TestingSessionLocal
        
        db = TestingSessionLocal()
        service = SubscriptionService(db)
        
        # Create multiple subscriptions
        for i in range(3):
            subscription_data = SubscriptionCreate(
                email=f"user{i}@example.com",
                name=f"User {i}",
                plan=PlanType.BASIC
            )
            service.create_subscription(subscription_data)
        
        result = service.get_all_subscriptions()
        assert len(result) == 3
        
        db.close()
