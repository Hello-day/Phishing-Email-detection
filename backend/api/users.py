"""
User Management API endpoints
"""

from typing import Any, Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime

from backend.core.database import get_db
from backend.core.security import get_current_user
from backend.core.permissions import (
    require_admin_role, require_super_admin_role, require_role,
    get_permission_checker, PermissionChecker, RolePermissions
)
from backend.models.user import User, UserRole, UserStatus
from backend.services.user_service import UserService
from backend.models.audit import AuditAction

router = APIRouter()

# Request/Response Models
class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    first_name: str
    last_name: str
    role: UserRole
    status: UserStatus
    is_active: bool
    is_verified: bool
    department: Optional[str]
    created_at: datetime
    last_login: Optional[datetime]
    failed_login_attempts: int

class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    department: Optional[str] = None
    phone: Optional[str] = None

class UserRoleUpdate(BaseModel):
    role: UserRole
    reason: str = Field(..., min_length=10, max_length=500)

class UserStatusUpdate(BaseModel):
    status: UserStatus
    is_active: bool
    reason: str = Field(..., min_length=10, max_length=500)

class UsersListResponse(BaseModel):
    users: List[UserResponse]
    total_count: int
    page: int
    page_size: int

@router.get("/profile", response_model=UserResponse)
async def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    """
    Get current user's profile
    """
    return UserResponse(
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
        last_login=current_user.last_login,
        failed_login_attempts=current_user.failed_login_attempts
    )

@router.put("/profile", response_model=UserResponse)
async def update_my_profile(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update current user's profile
    """
    user_service = UserService(db)
    
    try:
        # Update only provided fields
        update_data = {}
        if user_update.first_name is not None:
            update_data["first_name"] = user_update.first_name
        if user_update.last_name is not None:
            update_data["last_name"] = user_update.last_name
        if user_update.department is not None:
            update_data["department"] = user_update.department
        if user_update.phone is not None:
            update_data["phone"] = user_update.phone
        
        updated_user = await user_service.update_user(current_user.id, **update_data)
        
        # Log profile update
        await user_service.log_audit_event(
            user_id=current_user.id,
            action=AuditAction.PROFILE_UPDATE,
            details={"updated_fields": list(update_data.keys())}
        )
        
        return UserResponse(
            id=updated_user.id,
            email=updated_user.email,
            username=updated_user.username,
            first_name=updated_user.first_name,
            last_name=updated_user.last_name,
            role=updated_user.role,
            status=updated_user.status,
            is_active=updated_user.is_active,
            is_verified=updated_user.is_verified,
            department=updated_user.department,
            created_at=updated_user.created_at,
            last_login=updated_user.last_login,
            failed_login_attempts=updated_user.failed_login_attempts
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update profile: {str(e)}"
        )

@router.get("/list", response_model=UsersListResponse)
async def list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None),
    role: Optional[UserRole] = Query(None),
    status: Optional[UserStatus] = Query(None),
    is_active: Optional[bool] = Query(None),
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
    db: AsyncSession = Depends(get_db)
):
    """
    List all users with filtering and pagination (Admin only)
    """
    try:
        query = select(User)
        
        # Apply filters
        if search:
            query = query.where(
                or_(
                    User.email.ilike(f"%{search}%"),
                    User.username.ilike(f"%{search}%"),
                    User.first_name.ilike(f"%{search}%"),
                    User.last_name.ilike(f"%{search}%")
                )
            )
        
        if role:
            query = query.where(User.role == role)
        
        if status:
            query = query.where(User.status == status)
        
        if is_active is not None:
            query = query.where(User.is_active == is_active)
        
        # Get total count
        count_query = select(func.count(User.id))
        if search:
            count_query = count_query.where(
                or_(
                    User.email.ilike(f"%{search}%"),
                    User.username.ilike(f"%{search}%"),
                    User.first_name.ilike(f"%{search}%"),
                    User.last_name.ilike(f"%{search}%")
                )
            )
        if role:
            count_query = count_query.where(User.role == role)
        if status:
            count_query = count_query.where(User.status == status)
        if is_active is not None:
            count_query = count_query.where(User.is_active == is_active)
        
        count_result = await db.execute(count_query)
        total_count = count_result.scalar()
        
        # Apply pagination
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)
        query = query.order_by(User.created_at.desc())
        
        result = await db.execute(query)
        users = result.scalars().all()
        
        return UsersListResponse(
            users=[
                UserResponse(
                    id=user.id,
                    email=user.email,
                    username=user.username,
                    first_name=user.first_name,
                    last_name=user.last_name,
                    role=user.role,
                    status=user.status,
                    is_active=user.is_active,
                    is_verified=user.is_verified,
                    department=user.department,
                    created_at=user.created_at,
                    last_login=user.last_login,
                    failed_login_attempts=user.failed_login_attempts
                )
                for user in users
            ],
            total_count=total_count,
            page=page,
            page_size=page_size
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list users: {str(e)}"
        )

@router.get("/{user_id}", response_model=UserResponse)
async def get_user_by_id(
    user_id: int,
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user by ID (Admin only)
    """
    user_service = UserService(db)
    
    try:
        user = await user_service.get_user_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        return UserResponse(
            id=user.id,
            email=user.email,
            username=user.username,
            first_name=user.first_name,
            last_name=user.last_name,
            role=user.role,
            status=user.status,
            is_active=user.is_active,
            is_verified=user.is_verified,
            department=user.department,
            created_at=user.created_at,
            last_login=user.last_login,
            failed_login_attempts=user.failed_login_attempts
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get user: {str(e)}"
        )

@router.put("/{user_id}/role", response_model=UserResponse)
async def update_user_role(
    user_id: int,
    role_update: UserRoleUpdate,
    current_user: User = Depends(require_role([UserRole.SUPER_ADMIN])),
    db: AsyncSession = Depends(get_db)
):
    """
    Update user role (Super Admin only)
    """
    user_service = UserService(db)
    
    try:
        user = await user_service.get_user_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Prevent self-role change for safety
        if user_id == current_user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot change your own role"
            )
        
        # Update role
        updated_user = await user_service.update_user(user_id, role=role_update.role)
        
        # Log role change
        await user_service.log_audit_event(
            user_id=current_user.id,
            action=AuditAction.ROLE_CHANGE,
            details={
                "target_user_id": user_id,
                "target_user_email": user.email,
                "old_role": user.role.value,
                "new_role": role_update.role.value,
                "reason": role_update.reason
            }
        )
        
        return UserResponse(
            id=updated_user.id,
            email=updated_user.email,
            username=updated_user.username,
            first_name=updated_user.first_name,
            last_name=updated_user.last_name,
            role=updated_user.role,
            status=updated_user.status,
            is_active=updated_user.is_active,
            is_verified=updated_user.is_verified,
            department=updated_user.department,
            created_at=updated_user.created_at,
            last_login=updated_user.last_login,
            failed_login_attempts=updated_user.failed_login_attempts
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update user role: {str(e)}"
        )

@router.put("/{user_id}/status", response_model=UserResponse)
async def update_user_status(
    user_id: int,
    status_update: UserStatusUpdate,
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
    db: AsyncSession = Depends(get_db)
):
    """
    Update user status and activation (Admin only)
    """
    user_service = UserService(db)
    
    try:
        user = await user_service.get_user_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Prevent self-status change for safety
        if user_id == current_user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot change your own status"
            )
        
        # Update status
        updated_user = await user_service.update_user(
            user_id, 
            status=status_update.status,
            is_active=status_update.is_active
        )
        
        # Log status change
        await user_service.log_audit_event(
            user_id=current_user.id,
            action=AuditAction.ACCOUNT_STATUS_CHANGE,
            details={
                "target_user_id": user_id,
                "target_user_email": user.email,
                "old_status": user.status.value,
                "new_status": status_update.status.value,
                "old_active": user.is_active,
                "new_active": status_update.is_active,
                "reason": status_update.reason
            }
        )
        
        return UserResponse(
            id=updated_user.id,
            email=updated_user.email,
            username=updated_user.username,
            first_name=updated_user.first_name,
            last_name=updated_user.last_name,
            role=updated_user.role,
            status=updated_user.status,
            is_active=updated_user.is_active,
            is_verified=updated_user.is_verified,
            department=updated_user.department,
            created_at=updated_user.created_at,
            last_login=updated_user.last_login,
            failed_login_attempts=updated_user.failed_login_attempts
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update user status: {str(e)}"
        )

@router.delete("/{user_id}")
async def delete_user(
    user_id: int,
    current_user: User = Depends(require_role([UserRole.SUPER_ADMIN])),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete user account (Super Admin only)
    """
    user_service = UserService(db)
    
    try:
        user = await user_service.get_user_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Prevent self-deletion
        if user_id == current_user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete your own account"
            )
        
        # Store user info for audit log before deletion
        user_info = {
            "user_id": user.id,
            "email": user.email,
            "username": user.username,
            "role": user.role.value
        }
        
        # Delete user
        await user_service.delete_user(user_id)
        
        # Log user deletion
        await user_service.log_audit_event(
            user_id=current_user.id,
            action=AuditAction.USER_DELETE,
            details=user_info
        )
        
        return {"message": "User deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete user: {str(e)}"
        )

@router.get("/stats/overview")
async def get_user_stats(
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user statistics overview (Admin only)
    """
    try:
        # Total users
        total_users_query = select(func.count(User.id))
        total_result = await db.execute(total_users_query)
        total_users = total_result.scalar()
        
        # Active users
        active_users_query = select(func.count(User.id)).where(User.is_active == True)
        active_result = await db.execute(active_users_query)
        active_users = active_result.scalar()
        
        # Users by role
        role_stats = {}
        for role in UserRole:
            role_query = select(func.count(User.id)).where(User.role == role)
            role_result = await db.execute(role_query)
            role_stats[role.value] = role_result.scalar()
        
        # Users by status
        status_stats = {}
        for status_val in UserStatus:
            status_query = select(func.count(User.id)).where(User.status == status_val)
            status_result = await db.execute(status_query)
            status_stats[status_val.value] = status_result.scalar()
        
        return {
            "total_users": total_users,
            "active_users": active_users,
            "inactive_users": total_users - active_users,
            "role_distribution": role_stats,
            "status_distribution": status_stats
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get user statistics: {str(e)}"
        ) 