from fastapi import APIRouter, status, Depends
from sqlalchemy.orm import Session
from typing import List
from .models import SubscriptionCreate, SubscriptionResponse, SubscriptionUpdate
from .service import SubscriptionService
from .database import get_db

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])

def get_subscription_service(db: Session = Depends(get_db)) -> SubscriptionService:
    """Dependency to get subscription service with database session"""
    return SubscriptionService(db)

@router.post("/", response_model=SubscriptionResponse, status_code=status.HTTP_201_CREATED)
async def create_subscription(
    subscription: SubscriptionCreate,
    service: SubscriptionService = Depends(get_subscription_service)
):
    """
    Create a new subscription
    
    - **email**: Must contain @ symbol and be unique
    - **name**: Cannot be empty
    - **plan**: Must be one of: basic, premium
    """
    return service.create_subscription(subscription)

@router.get("/", response_model=List[SubscriptionResponse])
async def get_subscriptions(
    service: SubscriptionService = Depends(get_subscription_service)
):
    """Get all subscriptions"""
    return service.get_all_subscriptions()

@router.get("/{subscription_id}", response_model=SubscriptionResponse)
async def get_subscription(
    subscription_id: int,
    service: SubscriptionService = Depends(get_subscription_service)
):
    """Get subscription by ID"""
    return service.get_subscription_by_id(subscription_id)

@router.put("/{subscription_id}", response_model=SubscriptionResponse)
async def update_subscription(
    subscription_id: int,
    subscription_update: SubscriptionUpdate,
    service: SubscriptionService = Depends(get_subscription_service)
):
    """
    Update subscription by ID
    
    - **email**: Must contain @ symbol and be unique (optional)
    - **name**: Cannot be empty (optional)
    - **plan**: Must be one of: basic/premium (optional)
    """
    return service.update_subscription(subscription_id, subscription_update)

@router.delete("/{subscription_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_subscription(
    subscription_id: int,
    service: SubscriptionService = Depends(get_subscription_service)
):
    """Delete subscription by ID"""
    service.delete_subscription(subscription_id)
    return None

@router.patch("/{subscription_id}/toggle-active", response_model=SubscriptionResponse)
async def toggle_subscription_active(
    subscription_id: int,
    service: SubscriptionService = Depends(get_subscription_service)
):
    """
    Toggle subscription active status
    
    Switches between active (True) and inactive (False) status
    """
    return service.toggle_subscription_active(subscription_id)
