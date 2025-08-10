"""
Authentication API endpoints
"""

from datetime import timedelta
from typing import Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, EmailStr

from backend.core.database import get_db
from backend.core.security import (
    authenticate_user,
    create_access_token,
    get_current_user,
    get_password_hash,
    verify_token
)
from backend.core.config import get_settings
from backend.models.user import User, UserRole, UserStatus
from backend.services.user_service import UserService
from backend.models.audit import AuditLog, AuditAction

settings = get_settings()
router = APIRouter()

# Request/Response Models
class UserRegister(BaseModel):
    email: EmailStr
    username: str
    password: str
    first_name: str
    last_name: str
    department: str = None

class UserLogin(BaseModel):
    email: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: dict

class PasswordReset(BaseModel):
    email: EmailStr

class PasswordChange(BaseModel):
    current_password: str
    new_password: str

class UserProfile(BaseModel):
    id: int
    email: str
    username: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    role: UserRole
    status: UserStatus
    is_active: bool
    is_verified: bool
    department: Optional[str] = None
    created_at: Any
    last_login: Optional[Any] = None

@router.post("/register", response_model=dict)
async def register_user(
    user_data: UserRegister,
    db: AsyncSession = Depends(get_db)
):
    """
    Register a new user account
    """
    user_service = UserService(db)
    
    # Check if user already exists
    existing_user = await user_service.get_user_by_email(user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    existing_username = await user_service.get_user_by_username(user_data.username)
    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken"
        )
    
    # Create new user
    try:
        new_user = await user_service.create_user(
            email=user_data.email,
            username=user_data.username,
            password=user_data.password,
            first_name=user_data.first_name,
            last_name=user_data.last_name
        )
        
        return {
            "message": "User registered successfully",
            "user_id": new_user.id,
            "email": new_user.email,
            "status": "pending_verification"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )

@router.post("/login", response_model=Token)
async def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
):
    """
    User login with email/username and password
    """
    user_service = UserService(db)
    
    # Authenticate user
    user = await authenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email/username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check user status
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is deactivated"
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=access_token_expires
    )
    
    # Update last login
    await user_service.update_last_login(user.id)
    
    # Log successful login
    await user_service.log_audit_event(
        user_id=user.id,
        action=AuditAction.LOGIN,
        details={"login_method": "password", "ip_address": "unknown"}
    )
    
    return Token(
        access_token=access_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user={
            "id": user.id,
            "email": user.email,
            "username": user.username,
            "role": user.role.value,
            "first_name": user.first_name,
            "last_name": user.last_name
        }
    )

@router.get("/profile", response_model=UserProfile)
async def get_current_user_profile(
    current_user: User = Depends(get_current_user)
):
    """
    Get current user profile information
    """
    return UserProfile(
        id=current_user.id,
        email=current_user.email,
        username=current_user.username,
        first_name=current_user.first_name,
        last_name=current_user.last_name,
        role=current_user.role,
        status=current_user.status,
        is_active=current_user.is_active,
        is_verified=current_user.is_verified,
        department=current_user.department,
        created_at=current_user.created_at,
        last_login=current_user.last_login
    )

@router.post("/password/change")
async def change_password(
    password_data: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Change user password
    """
    user_service = UserService(db)
    
    # Verify current password
    user = await authenticate_user(current_user.email, password_data.current_password, db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Current password is incorrect"
        )
    
    # Update password
    try:
        await user_service.update_password(current_user.id, password_data.new_password)
        
        # Log password change
        await user_service.log_audit_event(
            user_id=current_user.id,
            action=AuditAction.PASSWORD_CHANGE,
            details={"changed_by": "user"}
        )
        
        return {"message": "Password changed successfully"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Password change failed: {str(e)}"
        )

@router.post("/password/reset")
async def request_password_reset(
    reset_data: PasswordReset,
    db: AsyncSession = Depends(get_db)
):
    """
    Request password reset email
    """
    user_service = UserService(db)
    
    user = await user_service.get_user_by_email(reset_data.email)
    if not user:
        # Don't reveal if email exists or not
        return {"message": "If the email exists, a reset link has been sent"}
    
    try:
        # Generate reset token and save to database
        reset_token = await user_service.create_password_reset_token(user.id)
        
        # TODO: Send email with reset link
        # For now, return success message
        
        # Log password reset request
        await user_service.log_audit_event(
            user_id=user.id,
            action=AuditAction.PASSWORD_RESET_REQUEST,
            details={"email": reset_data.email}
        )
        
        return {"message": "If the email exists, a reset link has been sent"}
    except Exception as e:
        return {"message": "If the email exists, a reset link has been sent"}

@router.post("/logout")
async def logout_user(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    User logout (invalidate session)
    """
    user_service = UserService(db)
    
    # Log logout event
    await user_service.log_audit_event(
        user_id=current_user.id,
        action=AuditAction.USER_LOGOUT,
        details={"logout_method": "manual"}
    )
    
    return {"message": "Logged out successfully"}

@router.get("/verify")
async def verify_token(
    current_user: User = Depends(get_current_user)
):
    """
    Verify if current token is valid
    """
    return {
        "valid": True,
        "user": {
            "id": current_user.id,
            "email": current_user.email,
            "role": current_user.role.value
        }
    } 