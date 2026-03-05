# AnasFlow MVP - API Routes
# File: backend/app/main.py

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
from datetime import timedelta
import os

from .database import get_db, engine
from .models import User, Platform, SubAccount, Agent, Base, init_db
from .auth import (
    get_password_hash,
    authenticate_user,
    create_access_token,
    get_current_user,
    ACCESS_TOKEN_EXPIRE_MINUTES
)
from .ghl_service import GoHighLevelService
from pydantic import BaseModel, EmailStr

# Initialize database tables
init_db(engine)

# Create FastAPI app
app = FastAPI(
    title="AnasFlow API",
    description="AI Agent Management Platform",
    version="0.1.0"
)

# CORS middleware (allow frontend to call API)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_URL", "http://localhost:5173")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# PYDANTIC SCHEMAS (Request/Response models)
# ============================================================================

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    company_name: str


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    company_name: str
    is_active: bool
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class PlatformConnect(BaseModel):
    platform_type: str  # "gohighlevel"
    api_key: str
    platform_name: str


class PlatformResponse(BaseModel):
    id: int
    platform_type: str
    platform_name: str
    is_active: bool
    last_sync_at: str = None
    
    class Config:
        from_attributes = True


class AgentResponse(BaseModel):
    id: int
    name: str
    agent_type: str
    status: str
    platform_name: str
    subaccount_name: str = None
    conversations_today: int = 0
    conversations_month: int = 0
    cost_month: float = 0.0
    
    class Config:
        from_attributes = True


# ============================================================================
# AUTH ROUTES
# ============================================================================

@app.post("/auth/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register new user"""
    
    # Check if email already exists
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )
    
    # Create user
    new_user = User(
        email=user_data.email,
        hashed_password=get_password_hash(user_data.password),
        full_name=user_data.full_name,
        company_name=user_data.company_name
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return new_user


@app.post("/auth/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """Login and get access token"""
    
    # Authenticate user
    user = authenticate_user(db, form_data.username, form_data.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email},
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


@app.get("/auth/me", response_model=UserResponse)
def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return current_user


# ============================================================================
# PLATFORM ROUTES
# ============================================================================

@app.post("/platforms/connect", response_model=PlatformResponse)
async def connect_platform(
    platform_data: PlatformConnect,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Connect a new platform (GoHighLevel, HubSpot, etc.)"""
    
    # Validate platform type
    if platform_data.platform_type not in ["gohighlevel", "hubspot", "custom"]:
        raise HTTPException(status_code=400, detail="Invalid platform type")
    
    # For GoHighLevel, test API key
    if platform_data.platform_type == "gohighlevel":
        ghl_service = GoHighLevelService(platform_data.api_key)
        is_valid = await ghl_service.test_connection()
        await ghl_service.close()
        
        if not is_valid:
            raise HTTPException(status_code=400, detail="Invalid GoHighLevel API key")
    
    # Create platform connection
    new_platform = Platform(
        user_id=current_user.id,
        platform_type=platform_data.platform_type,
        platform_name=platform_data.platform_name,
        api_key=platform_data.api_key,  # TODO: Encrypt in production!
        is_active=True
    )
    
    db.add(new_platform)
    db.commit()
    db.refresh(new_platform)
    
    return new_platform


@app.get("/platforms", response_model=List[PlatformResponse])
def get_platforms(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all connected platforms"""
    platforms = db.query(Platform).filter(Platform.user_id == current_user.id).all()
    return platforms


@app.post("/platforms/{platform_id}/sync")
async def sync_platform(
    platform_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Sync platform data (fetch sub-accounts and agents)"""
    
    # Get platform
    platform = db.query(Platform).filter(
        Platform.id == platform_id,
        Platform.user_id == current_user.id
    ).first()
    
    if not platform:
        raise HTTPException(status_code=404, detail="Platform not found")
    
    # Sync based on platform type
    if platform.platform_type == "gohighlevel":
        await sync_gohighlevel(platform, db)
    
    platform.last_sync_at = datetime.utcnow()
    db.commit()
    
    return {"message": "Sync completed successfully"}


async def sync_gohighlevel(platform: Platform, db: Session):
    """Sync GoHighLevel data"""
    from datetime import datetime
    
    ghl_service = GoHighLevelService(platform.api_key)
    
    # Get all locations (sub-accounts)
    locations = await ghl_service.get_locations()
    
    for loc in locations:
        loc_id = loc.get("id")
        loc_name = loc.get("name")
        
        # Create or update sub-account
        subaccount = db.query(SubAccount).filter(
            SubAccount.platform_subaccount_id == loc_id
        ).first()
        
        if not subaccount:
            subaccount = SubAccount(
                platform_id=platform.id,
                platform_subaccount_id=loc_id,
                name=loc_name,
                email=loc.get("email"),
                phone=loc.get("phone")
            )
            db.add(subaccount)
            db.flush()  # Get subaccount.id
        
        # Discover agents for this location
        agents_data = await ghl_service.discover_agents(loc_id)
        
        # Save agents
        for agent_type, agents_list in agents_data.items():
            for agent_info in agents_list:
                # Check if agent exists
                existing_agent = db.query(Agent).filter(
                    Agent.platform_agent_id == agent_info.get("id")
                ).first()
                
                if not existing_agent:
                    # Create new agent
                    new_agent = Agent(
                        user_id=platform.user_id,
                        platform_id=platform.id,
                        subaccount_id=subaccount.id,
                        platform_agent_id=agent_info.get("id"),
                        name=agent_info.get("name"),
                        agent_type=agent_info.get("type"),
                        status=agent_info.get("status", "active"),
                        conversations_today=agent_info.get("conversations_today", 0)
                    )
                    db.add(new_agent)
    
    db.commit()
    await ghl_service.close()


# ============================================================================
# AGENT ROUTES
# ============================================================================

@app.get("/agents", response_model=List[AgentResponse])
def get_agents(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all agents for current user"""
    
    agents = db.query(Agent).filter(Agent.user_id == current_user.id).all()
    
    # Format response
    response = []
    for agent in agents:
        platform = db.query(Platform).filter(Platform.id == agent.platform_id).first()
        subaccount = None
        if agent.subaccount_id:
            subaccount = db.query(SubAccount).filter(SubAccount.id == agent.subaccount_id).first()
        
        response.append({
            "id": agent.id,
            "name": agent.name,
            "agent_type": agent.agent_type,
            "status": agent.status,
            "platform_name": platform.platform_name if platform else "Unknown",
            "subaccount_name": subaccount.name if subaccount else None,
            "conversations_today": agent.conversations_today,
            "conversations_month": agent.conversations_month,
            "cost_month": agent.cost_month
        })
    
    return response


@app.get("/dashboard/stats")
def get_dashboard_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get dashboard statistics"""
    
    # Count agents
    total_agents = db.query(Agent).filter(Agent.user_id == current_user.id).count()
    active_agents = db.query(Agent).filter(
        Agent.user_id == current_user.id,
        Agent.status == "active"
    ).count()
    failed_agents = db.query(Agent).filter(
        Agent.user_id == current_user.id,
        Agent.status == "failed"
    ).count()
    
    # Count clients (sub-accounts)
    total_clients = db.query(SubAccount).join(Platform).filter(
        Platform.user_id == current_user.id
    ).count()
    
    # Sum conversations and costs
    agents = db.query(Agent).filter(Agent.user_id == current_user.id).all()
    total_conversations_today = sum(a.conversations_today for a in agents)
    total_cost_month = sum(a.cost_month for a in agents)
    
    return {
        "total_agents": total_agents,
        "active_agents": active_agents,
        "failed_agents": failed_agents,
        "total_clients": total_clients,
        "conversations_today": total_conversations_today,
        "cost_month": total_cost_month
    }


# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.get("/")
def root():
    """API health check"""
    return {
        "app": "AnasFlow API",
        "version": "0.1.0",
        "status": "running"
    }
