from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Optional
from datetime import datetime
from enum import Enum


# I will use only basic and premium plans for reference

class PlanType(str, Enum):
    """Available subscription plans"""
    BASIC = "basic"
    PREMIUM = "premium"
   

class SubscriptionBase(BaseModel):
    """Base subscription model with common fields"""
    email: str = Field(..., description="User email address")
    name: str = Field(..., min_length=1, description="User full name")
    plan: PlanType = Field(..., description="Subscription plan type")

    @field_validator('email')
    @classmethod
    def email_must_contain_at(cls, v):
        """Basic email validation - must contain @"""
        if '@' not in v:
            raise ValueError('Email must contain @ symbol')
        return v.lower().strip()

    @field_validator('name')
    @classmethod
    def name_must_not_be_empty(cls, v):
        """Name cannot be empty or only whitespace"""
        if not v.strip():
            raise ValueError('Name cannot be empty or only whitespace')
        return v.strip()

class SubscriptionCreate(SubscriptionBase):
    """Model for creating a new subscription"""
    pass

class SubscriptionUpdate(BaseModel):
    """Model for updating an existing subscription"""
    email: Optional[str] = Field(None, description="User email address")
    name: Optional[str] = Field(None, min_length=1, description="User full name")
    plan: Optional[PlanType] = Field(None, description="Subscription plan type")

    @field_validator('email')
    @classmethod
    def email_must_contain_at(cls, v):
        if v is not None and '@' not in v:
            raise ValueError('Email must contain @ symbol')
        return v.lower().strip() if v else v

    @field_validator('name')
    @classmethod
    def name_must_not_be_empty(cls, v):
        if v is not None and not v.strip():
            raise ValueError('Name cannot be empty or only whitespace')
        return v.strip() if v else v

class SubscriptionResponse(SubscriptionBase):
    """Model for subscription API responses"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    is_active: bool = True
    created_at: datetime
    updated_at: Optional[datetime] = None

class SubscriptionList(BaseModel):
    """Model for paginated subscription list response"""
    subscriptions: list[SubscriptionResponse]
    total: int
    page: int = 1
    size: int = 10
