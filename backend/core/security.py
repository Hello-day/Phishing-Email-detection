"""
Security utilities for authentication and authorization
JWT token management, password hashing, and user verification
"""

from datetime import datetime, timedelta
from typing import Optional, Union
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from passlib.context import CryptContext
from jose import JWTError, jwt
import secrets
import logging

from .config import get_settings
from .database import get_db
from backend.models.user import User, UserRole
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

# Get settings
settings = get_settings()

# Configure logging
logger = logging.getLogger(__name__)

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Security scheme
security = HTTPBearer()

class SecurityUtils:
    """Utility class for security operations"""
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """
        Verify a plain password against its hash
        """
        return pwd_context.verify(plain_password, hashed_password)
    
    @staticmethod
    def get_password_hash(password: str) -> str:
        """
        Hash a password for storage
        """
        return pwd_context.hash(password)
    
    @staticmethod
    def generate_secure_token() -> str:
        """
        Generate a secure random token
        """
        return secrets.token_urlsafe(32)

class TokenManager:
    """JWT token management"""
    
    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """
        Create JWT access token
        """
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire, "type": "access"})
        
        encoded_jwt = jwt.encode(
            to_encode, 
            settings.SECRET_KEY, 
            algorithm=settings.ALGORITHM
        )
        
        return encoded_jwt
    
    @staticmethod
    def create_refresh_token(data: dict) -> str:
        """
        Create JWT refresh token
        """
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        
        to_encode.update({"exp": expire, "type": "refresh"})
        
        encoded_jwt = jwt.encode(
            to_encode,
            settings.SECRET_KEY,
            algorithm=settings.ALGORITHM
        )
        
        return encoded_jwt
    
    @staticmethod
    def verify_token(token: str, token_type: str = "access") -> Optional[dict]:
        """
        Verify and decode JWT token
        """
        try:
            payload = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=[settings.ALGORITHM]
            )
            
            # Check token type
            if payload.get("type") != token_type:
                return None
            
            # Check expiration
            exp = payload.get("exp")
            if exp and datetime.utcnow().timestamp() > exp:
                return None
            
            return payload
            
        except JWTError as e:
            logger.warning(f"JWT verification failed: {e}")
            return None

# Module-level convenience functions for backward compatibility
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    return TokenManager.create_access_token(data, expires_delta)

def get_password_hash(password: str) -> str:
    """Hash a password for storage"""
    return SecurityUtils.get_password_hash(password)

def verify_token(token: str, token_type: str = "access") -> Optional[dict]:
    """Verify and decode JWT token"""
    return TokenManager.verify_token(token, token_type)

async def authenticate_user(
    email: str, 
    password: str, 
    db: AsyncSession
) -> Optional[User]:
    """
    Authenticate user with email and password
    """
    try:
        # Debug logging
        logger.info(f"Authenticating user: {email}")
        logger.info(f"Database session type: {type(db)}")
        
        # Get user by email directly from database
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        
        if not user:
            logger.info(f"User not found: {email}")
            return None
        
        logger.info(f"User found: {user.email}, active: {user.is_active}")
        
        if not SecurityUtils.verify_password(password, user.hashed_password):
            logger.info(f"Password verification failed for: {email}")
            return None
        
        logger.info(f"Authentication successful for: {email}")
        return user
        
    except Exception as e:
        logger.error(f"Authentication error: {e}")
        logger.error(f"Error type: {type(e)}")
        logger.error(f"DB type: {type(db)}")
        return None

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> User:
    """
    Get current authenticated user from JWT token
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Verify token
        payload = TokenManager.verify_token(credentials.credentials)
        if payload is None:
            raise credentials_exception
        
        # Get user ID from token
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
        
        # Get user from database
        result = await db.execute(select(User).where(User.id == int(user_id)))
        user = result.scalar_one_or_none()
        
        if user is None:
            raise credentials_exception
        
        return user
        
    except Exception as e:
        logger.warning(f"Token validation failed: {e}")
        raise credentials_exception

async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Get current active user (not disabled)
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    return current_user

async def get_current_admin_user(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """
    Get current user with admin privileges
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    return current_user

class PermissionChecker:
    """Permission checking utilities"""
    
    @staticmethod
    def can_manage_blacklist(user: User) -> bool:
        """Check if user can manage blacklist"""
        return user.role in [UserRole.ADMIN, UserRole.SECURITY_ANALYST]
    
    @staticmethod
    def can_process_appeals(user: User) -> bool:
        """Check if user can process appeals"""
        return user.role in [UserRole.ADMIN, UserRole.SECURITY_ANALYST]
    
    @staticmethod
    def can_view_audit_logs(user: User) -> bool:
        """Check if user can view audit logs"""
        return user.role in [UserRole.ADMIN, UserRole.SECURITY_ANALYST]
    
    @staticmethod
    def can_manage_users(user: User) -> bool:
        """Check if user can manage other users"""
        return user.role == UserRole.ADMIN
    
    @staticmethod
    def can_configure_ai_models(user: User) -> bool:
        """Check if user can configure AI models"""
        return user.role == UserRole.ADMIN

def require_permission(permission_func):
    """
    Decorator to require specific permissions
    """
    def decorator(func):
        async def wrapper(*args, **kwargs):
            # Get current user from dependencies
            current_user = kwargs.get("current_user")
            if not current_user or not permission_func(current_user):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Insufficient permissions"
                )
            return await func(*args, **kwargs)
        return wrapper
    return decorator

def require_role(allowed_roles: List[UserRole]):
    """
    Dependency function to require specific user roles
    """
    def role_checker(current_user: User = Depends(get_current_active_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return current_user
    return role_checker

# Export commonly used items
__all__ = [
    "SecurityUtils",
    "TokenManager", 
    "authenticate_user",
    "get_current_user",
    "get_current_active_user",
    "get_current_admin_user",
    "PermissionChecker",
    "require_permission",
    "require_role"
] 