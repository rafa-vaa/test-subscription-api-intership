from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.sql import func
import os
from datetime import datetime

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./subscriptions.db")

# SQLAlchemy setup 
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class SubscriptionDB(Base):
    """SQLAlchemy model for subscription table"""
    __tablename__ = "subscriptions"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    plan = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)

def create_tables():
    """Create database tables"""
    Base.metadata.create_all(bind=engine)

def get_db():
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class SubscriptionRepository:
    """Repository pattern for database operations"""
    
    def __init__(self, db_session):
        self.db = db_session
    
    def create(self, subscription_data):
        """Create a new subscription in the database"""
        db_subscription = SubscriptionDB(
            email=subscription_data.email,
            name=subscription_data.name,
            plan=subscription_data.plan.value,
            is_active=True,
            created_at=datetime.utcnow()
        )
        self.db.add(db_subscription)
        self.db.commit()
        self.db.refresh(db_subscription)
        return db_subscription
    
    def get_all(self):
        """Get all subscriptions from database"""
        return self.db.query(SubscriptionDB).all()
    
    def get_by_id(self, subscription_id):
        """Get subscription by ID"""
        return self.db.query(SubscriptionDB).filter(SubscriptionDB.id == subscription_id).first()
    
    def get_by_email(self, email):
        """Get subscription by email"""
        return self.db.query(SubscriptionDB).filter(SubscriptionDB.email == email.lower()).first()
    
    def update(self, subscription_id, update_data):
        """Update subscription by ID"""
        db_subscription = self.get_by_id(subscription_id)
        if db_subscription:
            for field, value in update_data.items():
                setattr(db_subscription, field, value)
            db_subscription.updated_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(db_subscription)
        return db_subscription
    
    def delete(self, subscription_id):
        """Delete subscription by ID"""
        db_subscription = self.get_by_id(subscription_id)
        if db_subscription:
            self.db.delete(db_subscription)
            self.db.commit()
            return True
        return False
    
    def toggle_active(self, subscription_id):
        """Toggle the status of a subscription"""
        db_subscription = self.get_by_id(subscription_id)
        if db_subscription:
            db_subscription.is_active = not db_subscription.is_active
            db_subscription.updated_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(db_subscription)
        return db_subscription
