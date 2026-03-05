# AnasFlow MVP - Database Models
# File: backend/app/models.py

from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Float
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class User(Base):
    """User account (agency owner)"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    company_name = Column(String)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    platforms = relationship("Platform", back_populates="user", cascade="all, delete-orphan")
    agents = relationship("Agent", back_populates="user", cascade="all, delete-orphan")


class Platform(Base):
    """Connected platform (GoHighLevel, HubSpot, etc.)"""
    __tablename__ = "platforms"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    platform_type = Column(String, nullable=False)  # "gohighlevel", "hubspot", "custom"
    platform_name = Column(String)  # User-friendly name
    
    # API Credentials (encrypted in production!)
    api_key = Column(String)
    access_token = Column(String)
    refresh_token = Column(String)
    token_expires_at = Column(DateTime)
    
    # Platform-specific IDs
    platform_account_id = Column(String)  # GHL agency ID, HubSpot portal ID, etc.
    
    is_active = Column(Boolean, default=True)
    last_sync_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="platforms")
    agents = relationship("Agent", back_populates="platform", cascade="all, delete-orphan")
    subaccounts = relationship("SubAccount", back_populates="platform", cascade="all, delete-orphan")


class SubAccount(Base):
    """Sub-account / Client (e.g., GHL sub-account)"""
    __tablename__ = "subaccounts"
    
    id = Column(Integer, primary_key=True, index=True)
    platform_id = Column(Integer, ForeignKey("platforms.id"), nullable=False)
    
    # Platform-specific ID
    platform_subaccount_id = Column(String, unique=True, index=True, nullable=False)
    
    # Sub-account details
    name = Column(String, nullable=False)  # "Sunset Salon", "Joe's Gym"
    email = Column(String)
    phone = Column(String)
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_sync_at = Column(DateTime)
    
    # Relationships
    platform = relationship("Platform", back_populates="subaccounts")
    agents = relationship("Agent", back_populates="subaccount", cascade="all, delete-orphan")


class Agent(Base):
    """AI Agent (chatbot, voice bot, workflow, etc.)"""
    __tablename__ = "agents"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    platform_id = Column(Integer, ForeignKey("platforms.id"), nullable=False)
    subaccount_id = Column(Integer, ForeignKey("subaccounts.id"))  # Optional (for platform agents)
    
    # Platform-specific ID
    platform_agent_id = Column(String, index=True)
    
    # Agent details
    name = Column(String, nullable=False)  # "Website Chatbot", "Voice AI"
    agent_type = Column(String, nullable=False)  # "chatbot", "voice", "workflow", "review_ai"
    description = Column(Text)
    
    # Status
    status = Column(String, default="active")  # "active", "paused", "failed", "unknown"
    last_status_check = Column(DateTime)
    
    # Channels (for chatbots)
    channels = Column(String)  # JSON string: ["website", "instagram", "facebook"]
    
    # Metadata (platform-specific data)
    metadata = Column(Text)  # JSON string
    
    # Analytics (updated periodically)
    conversations_today = Column(Integer, default=0)
    conversations_month = Column(Integer, default=0)
    cost_today = Column(Float, default=0.0)
    cost_month = Column(Float, default=0.0)
    avg_response_time = Column(Float)  # seconds
    success_rate = Column(Float)  # percentage
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_sync_at = Column(DateTime)
    
    # Relationships
    user = relationship("User", back_populates="agents")
    platform = relationship("Platform", back_populates="agents")
    subaccount = relationship("SubAccount", back_populates="agents")
    alerts = relationship("Alert", back_populates="agent", cascade="all, delete-orphan")


class Alert(Base):
    """Alert/Notification for agent failures, cost spikes, etc."""
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(Integer, ForeignKey("agents.id"), nullable=False)
    
    alert_type = Column(String, nullable=False)  # "agent_down", "cost_spike", "slow_response"
    severity = Column(String, default="warning")  # "info", "warning", "critical"
    message = Column(Text)
    
    is_resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    agent = relationship("Agent", back_populates="alerts")


# Database initialization
def init_db(engine):
    """Create all tables"""
    Base.metadata.create_all(bind=engine)
