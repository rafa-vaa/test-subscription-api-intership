from typing import List, Optional
from sqlalchemy.orm import Session
from .models import SubscriptionCreate, SubscriptionResponse, SubscriptionUpdate
from .database import SubscriptionRepository
from fastapi import HTTPException

class SubscriptionService:
    """Business logic for subscription operations"""
    
    def __init__(self, db_session: Session):
        self.repository = SubscriptionRepository(db_session)
    
    def create_subscription(self, subscription_data: SubscriptionCreate) -> SubscriptionResponse:
        """Create a new subscription given certain restrictions (unique email in this case)"""
        
        # Check for email uniqueness
        existing = self.repository.get_by_email(subscription_data.email)
        if existing:
            raise HTTPException(
                status_code=409, 
                detail=f"Email {subscription_data.email} is already registered"
            )
        
        # Create subscription using repository
        db_subscription = self.repository.create(subscription_data)
        
        # Convert SQLAlchemy model to Pydantic response model
        return SubscriptionResponse.model_validate(db_subscription)
    
    def get_all_subscriptions(self) -> List[SubscriptionResponse]:
        """Get all subscriptions"""
        subscriptions = self.repository.get_all()
        return [SubscriptionResponse.model_validate(sub) for sub in subscriptions]
    
    def get_subscription_by_id(self, subscription_id: int) -> SubscriptionResponse:
        """Get subscription by ID"""
        subscription = self.repository.get_by_id(subscription_id)
        if not subscription:
            raise HTTPException(
                status_code=404,
                detail=f"Subscription with id {subscription_id} not found"
            )
        return SubscriptionResponse.model_validate(subscription)
    
    def update_subscription(self, subscription_id: int, subscription_data: SubscriptionUpdate) -> SubscriptionResponse:
        """Update a subscription"""
        # Check if subscription exists
        existing_subscription = self.repository.get_by_id(subscription_id)
        if not existing_subscription:
            raise HTTPException(
                status_code=404,
                detail=f"Subscription with id {subscription_id} not found"
            )
        
        # Check email uniqueness if email is being updated
        update_dict = subscription_data.model_dump(exclude_unset=True)
        if 'email' in update_dict:
            email_subscription = self.repository.get_by_email(update_dict['email'])
            if email_subscription and email_subscription.id != subscription_id:
                raise HTTPException(
                    status_code=409,
                    detail=f"Email {update_dict['email']} is already registered"
                )
        
        # Convert plan enum to string if present
        if 'plan' in update_dict:
            update_dict['plan'] = update_dict['plan'].value
        
        # Update subscription
        updated_subscription = self.repository.update(subscription_id, update_dict)
        return SubscriptionResponse.model_validate(updated_subscription)
    
    def delete_subscription(self, subscription_id: int) -> bool:
        """Delete a subscription"""
        # Check if subscription exists
        existing_subscription = self.repository.get_by_id(subscription_id)
        if not existing_subscription:
            raise HTTPException(
                status_code=404,
                detail=f"Subscription with id {subscription_id} not found"
            )
        
        return self.repository.delete(subscription_id)
    
    def toggle_subscription_active(self, subscription_id: int) -> SubscriptionResponse:
        """Toggle subscription active status"""
        subscription = self.repository.toggle_active(subscription_id)
        if not subscription:
            raise HTTPException(
                status_code=404,
                detail=f"Subscription with id {subscription_id} not found"
            )
        return SubscriptionResponse.model_validate(subscription)
