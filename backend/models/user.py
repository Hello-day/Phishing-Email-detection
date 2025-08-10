"""
User model with authentication and role-based access control
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional

from backend.core.database import Base

class UserRole(PyEnum):
    """User role enumeration"""
    USER = "user"
    SECURITY_ANALYST = "security_analyst"
    ADMIN = "admin"
    SUPER_ADMIN = "super_admin"

class UserStatus(PyEnum):
    """User status enumeration"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    PENDING_VERIFICATION = "pending_verification"

class User(Base):
    """
    User model for authentication and authorization
    """
    
    __tablename__ = "users"
    
    # Primary fields
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    
    # Personal information
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    
    # Role and permissions
    role = Column(Enum(UserRole), default=UserRole.USER, nullable=False)
    status = Column(Enum(UserStatus), default=UserStatus.PENDING_VERIFICATION, nullable=False)
    
    # Status flags
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    is_superuser = Column(Boolean, default=False, nullable=False)
    
    # Authentication fields
    last_login = Column(DateTime(timezone=True), nullable=True)
    failed_login_attempts = Column(Integer, default=0, nullable=False)
    last_failed_login = Column(DateTime(timezone=True), nullable=True)
    password_reset_token = Column(String(255), nullable=True)
    password_reset_expires = Column(DateTime(timezone=True), nullable=True)
    verification_token = Column(String(255), nullable=True)
    verification_expires = Column(DateTime(timezone=True), nullable=True)
    
    # Audit fields
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    created_by = Column(Integer, nullable=True)  # ID of user who created this account
    last_modified_by = Column(Integer, nullable=True)
    
    # Profile fields
    department = Column(String(100), nullable=True)
    phone = Column(String(20), nullable=True)
    timezone = Column(String(50), default="UTC", nullable=False)
    language = Column(String(10), default="en", nullable=False)
    
    # Security preferences
    two_factor_enabled = Column(Boolean, default=False, nullable=False)
    two_factor_secret = Column(String(32), nullable=True)
    session_timeout_minutes = Column(Integer, default=30, nullable=False)
    
    # Usage statistics
    login_count = Column(Integer, default=0, nullable=False)
    last_activity = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    # Note: These will be defined in other model files to avoid circular imports
    # email_analyses = relationship("EmailAnalysis", back_populates="user")
    # appeals = relationship("Appeal", back_populates="user")
    # audit_logs = relationship("AuditLog", foreign_keys="AuditLog.user_id", back_populates="user")
    
    def __repr__(self) -> str:
        return f"<User(id={self.id}, email='{self.email}', role='{self.role.value}')>"
    
    @property
    def full_name(self) -> str:
        """Get user's full name"""
        return f"{self.first_name} {self.last_name}"
    
    @property 
    def is_admin(self) -> bool:
        """Check if user has admin role"""
        return self.role == UserRole.ADMIN
    
    @property
    def is_security_analyst(self) -> bool:
        """Check if user has security analyst role"""
        return self.role == UserRole.SECURITY_ANALYST
    
    @property
    def can_manage_security(self) -> bool:
        """Check if user can manage security features"""
        return self.role in [UserRole.ADMIN, UserRole.SECURITY_ANALYST]
    
    @property
    def is_locked(self) -> bool:
        """Check if user account is locked due to failed login attempts"""
        return self.failed_login_attempts >= 5
    
    @property
    def needs_password_reset(self) -> bool:
        """Check if password reset is required"""
        if not self.password_reset_expires:
            return False
        return datetime.utcnow() > self.password_reset_expires
    
    def reset_failed_login_attempts(self) -> None:
        """Reset failed login attempt counter"""
        self.failed_login_attempts = 0
        self.last_failed_login = None
    
    def increment_failed_login_attempts(self) -> None:
        """Increment failed login attempt counter"""
        self.failed_login_attempts += 1
        self.last_failed_login = datetime.utcnow()
    
    def update_last_login(self) -> None:
        """Update last login timestamp and increment login count"""
        self.last_login = datetime.utcnow()
        self.last_activity = datetime.utcnow()
        self.login_count += 1
        self.reset_failed_login_attempts()
    
    def update_activity(self) -> None:
        """Update last activity timestamp"""
        self.last_activity = datetime.utcnow()

class UserSession(Base):
    """
    User session tracking for security audit
    """
    
    __tablename__ = "user_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, index=True)
    session_token = Column(String(255), unique=True, nullable=False, index=True)
    
    # Session details
    ip_address = Column(String(45), nullable=True)  # Support IPv6
    user_agent = Column(Text, nullable=True)
    device_fingerprint = Column(String(255), nullable=True)
    
    # Session lifecycle
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    last_activity = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    ended_at = Column(DateTime(timezone=True), nullable=True)
    
    # Session status
    is_active = Column(Boolean, default=True, nullable=False)
    end_reason = Column(String(50), nullable=True)  # logout, timeout, admin_revoke, etc.
    
    def __repr__(self) -> str:
        return f"<UserSession(id={self.id}, user_id={self.user_id}, active={self.is_active})>"
    
    @property
    def is_expired(self) -> bool:
        """Check if session is expired"""
        return datetime.utcnow() > self.expires_at
    
    @property
    def duration_minutes(self) -> int:
        """Get session duration in minutes"""
        if self.ended_at:
            end_time = self.ended_at
        else:
            end_time = datetime.utcnow()
        
        duration = end_time - self.created_at
        return int(duration.total_seconds() / 60)

# Index definitions for better query performance
from sqlalchemy import Index

# User indexes
Index('idx_user_email_status', User.email, User.status)
Index('idx_user_role_active', User.role, User.is_active)
Index('idx_user_created_at', User.created_at)
Index('idx_user_last_login', User.last_login)

# Session indexes
Index('idx_session_user_active', UserSession.user_id, UserSession.is_active)
Index('idx_session_expires', UserSession.expires_at)
Index('idx_session_created', UserSession.created_at) 