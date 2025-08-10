"""
Test Configuration and Fixtures
Global test setup for FastAPI backend testing
"""

import pytest
import asyncio
from typing import AsyncGenerator, Generator
from httpx import AsyncClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.main import app
from backend.database import get_db, Base
from backend.models.user import User
from backend.models.threat_entry import ThreatEntry
from backend.models.whitelist_entry import WhitelistEntry
from backend.models.user_appeal import UserAppeal
from backend.models.audit_log import AuditLog
from backend.models.ai_model import AIModelConfig
from backend.auth.security import create_access_token, get_password_hash

# Test database URL (SQLite in-memory)
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

# Create test engine
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
async def db_session():
    """Create a fresh database session for each test."""
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        # Drop all tables after test
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
async def client(db_session) -> AsyncGenerator[AsyncClient, None]:
    """Create a test client with database dependency override."""
    
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
    
    app.dependency_overrides.clear()


@pytest.fixture
def test_user_data():
    """Sample user data for testing."""
    return {
        "email": "test@example.com",
        "username": "testuser",
        "first_name": "Test",
        "last_name": "User",
        "password": "testpassword123",
        "role": "user"
    }


@pytest.fixture
def test_admin_data():
    """Sample admin user data for testing."""
    return {
        "email": "admin@example.com",
        "username": "admin",
        "first_name": "Admin",
        "last_name": "User",
        "password": "adminpassword123",
        "role": "admin"
    }


@pytest.fixture
async def test_user(db_session, test_user_data):
    """Create a test user in the database."""
    user = User(
        email=test_user_data["email"],
        username=test_user_data["username"],
        first_name=test_user_data["first_name"],
        last_name=test_user_data["last_name"],
        hashed_password=get_password_hash(test_user_data["password"]),
        role=test_user_data["role"],
        is_active=True,
        is_verified=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
async def test_admin(db_session, test_admin_data):
    """Create a test admin user in the database."""
    admin = User(
        email=test_admin_data["email"],
        username=test_admin_data["username"],
        first_name=test_admin_data["first_name"],
        last_name=test_admin_data["last_name"],
        hashed_password=get_password_hash(test_admin_data["password"]),
        role=test_admin_data["role"],
        is_active=True,
        is_verified=True
    )
    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)
    return admin


@pytest.fixture
def user_token(test_user):
    """Create a JWT token for the test user."""
    return create_access_token(data={"sub": test_user.email})


@pytest.fixture
def admin_token(test_admin):
    """Create a JWT token for the test admin."""
    return create_access_token(data={"sub": test_admin.email})


@pytest.fixture
def auth_headers(user_token):
    """Create authorization headers for regular user."""
    return {"Authorization": f"Bearer {user_token}"}


@pytest.fixture
def admin_headers(admin_token):
    """Create authorization headers for admin user."""
    return {"Authorization": f"Bearer {admin_token}"}


@pytest.fixture
async def sample_threat_entries(db_session):
    """Create sample threat entries for testing."""
    entries = [
        ThreatEntry(
            value="malicious-site.com",
            entry_type="domain",
            threat_level="high",
            description="Known phishing domain",
            source="AI_DETECTION",
            block_count=15,
            created_by_user_id=1
        ),
        ThreatEntry(
            value="192.168.1.100",
            entry_type="ip",
            threat_level="medium",
            description="Suspicious IP address",
            source="MANUAL",
            block_count=3,
            created_by_user_id=1
        ),
        ThreatEntry(
            value="scam-email.net",
            entry_type="domain",
            threat_level="critical",
            description="Active phishing campaign",
            source="EXTERNAL_FEED",
            block_count=50,
            created_by_user_id=1
        )
    ]
    
    for entry in entries:
        db_session.add(entry)
    db_session.commit()
    
    return entries


@pytest.fixture
async def sample_whitelist_entries(db_session):
    """Create sample whitelist entries for testing."""
    entries = [
        WhitelistEntry(
            value="trusted-site.com",
            entry_type="domain",
            trust_level="high",
            description="Corporate website",
            source="MANUAL",
            pass_count=100,
            created_by_user_id=1
        ),
        WhitelistEntry(
            value="10.0.0.1",
            entry_type="ip",
            trust_level="medium",
            description="Internal server",
            source="MANUAL",
            pass_count=25,
            created_by_user_id=1
        )
    ]
    
    for entry in entries:
        db_session.add(entry)
    db_session.commit()
    
    return entries


@pytest.fixture
async def sample_user_appeals(db_session, test_user):
    """Create sample user appeals for testing."""
    appeals = [
        UserAppeal(
            user_id=test_user.id,
            domain="example.com",
            appeal_type="review_request",
            reason="This is a legitimate business email",
            status="pending",
            priority="medium",
            email_content="Subject: Meeting Reminder\n\nDear colleague..."
        ),
        UserAppeal(
            user_id=test_user.id,
            domain="newsletter.com",
            appeal_type="false_positive",
            reason="This is a subscribed newsletter",
            status="approved",
            priority="low",
            email_content="Subject: Weekly Newsletter\n\nHello subscriber..."
        )
    ]
    
    for appeal in appeals:
        db_session.add(appeal)
    db_session.commit()
    
    return appeals


@pytest.fixture
async def sample_ai_models(db_session):
    """Create sample AI model configurations for testing."""
    models = [
        AIModelConfig(
            name="Local Security Model",
            model_type="local",
            version="1.0.0",
            status="ready",
            is_enabled=True,
            endpoint_url="http://localhost:8001/analyze",
            parameters={"threshold": 0.7, "max_tokens": 1000},
            success_rate=0.95,
            average_response_time_ms=150,
            throughput_per_hour=1000
        ),
        AIModelConfig(
            name="OpenAI GPT-4",
            model_type="api",
            version="gpt-4-0613",
            status="ready",
            is_enabled=True,
            endpoint_url="https://api.openai.com/v1/chat/completions",
            parameters={"temperature": 0.3, "max_tokens": 1500},
            success_rate=0.98,
            average_response_time_ms=2000,
            throughput_per_hour=100
        )
    ]
    
    for model in models:
        db_session.add(model)
    db_session.commit()
    
    return models


@pytest.fixture
def sample_email_content():
    """Sample email content for analysis testing."""
    return {
        "legitimate": """
Subject: Team Meeting Tomorrow

Hi everyone,

Just a reminder that we have our weekly team meeting tomorrow at 2 PM in the conference room.

Please bring your project updates.

Best regards,
John Smith
Project Manager
""",
        "phishing": """
Subject: URGENT: Verify Your Account Now!

Dear Customer,

Your account has been temporarily suspended due to suspicious activity.
You must verify your identity immediately by clicking the link below:

http://suspicious-verification-site.com/verify?token=abc123

If you do not verify within 24 hours, your account will be permanently closed.

Security Team
""",
        "spam": """
Subject: Congratulations! You've Won $1,000,000!

WINNER NOTIFICATION!!!

You have been selected as the lucky winner of our international lottery!
To claim your prize of $1,000,000, please send us your personal information:

- Full Name
- Address  
- Bank Account Details
- Social Security Number

Reply immediately to claim your prize!
"""
    }


@pytest.fixture
def mock_ai_analysis_response():
    """Mock AI analysis response for testing."""
    return {
        "risk_score": 0.85,
        "threat_level": "high",
        "confidence": 0.92,
        "explanation": "This email contains multiple phishing indicators including urgent language, suspicious links, and requests for personal information.",
        "detected_patterns": [
            "urgent_language",
            "suspicious_url",
            "account_threat",
            "time_pressure"
        ],
        "recommendations": [
            "Do not click any links",
            "Do not provide personal information",
            "Report to security team",
            "Delete the email"
        ]
    }


# Utility functions for tests
def create_test_user_dict(**overrides):
    """Create a test user dictionary with optional overrides."""
    default = {
        "email": "test@example.com",
        "username": "testuser",
        "first_name": "Test",
        "last_name": "User",
        "password": "testpassword123",
        "role": "user"
    }
    default.update(overrides)
    return default


def create_test_threat_entry_dict(**overrides):
    """Create a test threat entry dictionary with optional overrides."""
    default = {
        "value": "malicious-site.com",
        "entry_type": "domain",
        "threat_level": "high",
        "description": "Test threat entry",
        "source": "MANUAL"
    }
    default.update(overrides)
    return default


def create_test_appeal_dict(**overrides):
    """Create a test appeal dictionary with optional overrides."""
    default = {
        "domain": "example.com",
        "appeal_type": "review_request",
        "reason": "This appears to be a false positive",
        "priority": "medium",
        "email_content": "Test email content"
    }
    default.update(overrides)
    return default
