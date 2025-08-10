"""
Role-Based Access Control (RBAC) System
==================================================
Implements permission checking and role-based access control
"""

from functools import wraps
from typing import List, Optional, Union
from fastapi import HTTPException, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.database import get_db
from backend.core.security import get_current_user
from backend.models.user import User, UserRole


class PermissionError(HTTPException):
    """Custom exception for permission errors"""
    def __init__(self, detail: str = "Insufficient permissions"):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail
        )


class RolePermissions:
    """Define permissions for each role"""
    
    # Basic permissions
    CAN_LOGIN = "can_login"
    CAN_VIEW_DASHBOARD = "can_view_dashboard"
    CAN_ANALYZE_EMAIL = "can_analyze_email"
    CAN_VIEW_PROFILE = "can_view_profile"
    CAN_UPDATE_PROFILE = "can_update_profile"
    
    # Security management permissions
    CAN_MANAGE_BLACKLIST = "can_manage_blacklist"
    CAN_MANAGE_WHITELIST = "can_manage_whitelist"
    CAN_VIEW_SECURITY_EVENTS = "can_view_security_events"
    CAN_SUBMIT_APPEALS = "can_submit_appeals"
    
    # Admin permissions
    CAN_MANAGE_USERS = "can_manage_users"
    CAN_VIEW_AUDIT_LOGS = "can_view_audit_logs"
    CAN_MANAGE_APPEALS = "can_manage_appeals"
    CAN_MANAGE_AI_MODELS = "can_manage_ai_models"
    CAN_VIEW_SYSTEM_HEALTH = "can_view_system_health"
    CAN_MANAGE_SYSTEM_CONFIG = "can_manage_system_config"
    
    # Super admin permissions
    CAN_MANAGE_ROLES = "can_manage_roles"
    CAN_DELETE_USERS = "can_delete_users"
    CAN_VIEW_ALL_DATA = "can_view_all_data"
    
    # Role permission mapping
    ROLE_PERMISSIONS = {
        UserRole.USER: [
            CAN_LOGIN,
            CAN_VIEW_DASHBOARD,
            CAN_ANALYZE_EMAIL,
            CAN_VIEW_PROFILE,
            CAN_UPDATE_PROFILE,
            CAN_SUBMIT_APPEALS,
        ],
        UserRole.SECURITY_ANALYST: [
            CAN_LOGIN,
            CAN_VIEW_DASHBOARD,
            CAN_ANALYZE_EMAIL,
            CAN_VIEW_PROFILE,
            CAN_UPDATE_PROFILE,
            CAN_SUBMIT_APPEALS,
            CAN_MANAGE_BLACKLIST,
            CAN_MANAGE_WHITELIST,
            CAN_VIEW_SECURITY_EVENTS,
        ],
        UserRole.ADMIN: [
            CAN_LOGIN,
            CAN_VIEW_DASHBOARD,
            CAN_ANALYZE_EMAIL,
            CAN_VIEW_PROFILE,
            CAN_UPDATE_PROFILE,
            CAN_SUBMIT_APPEALS,
            CAN_MANAGE_BLACKLIST,
            CAN_MANAGE_WHITELIST,
            CAN_VIEW_SECURITY_EVENTS,
            CAN_MANAGE_USERS,
            CAN_VIEW_AUDIT_LOGS,
            CAN_MANAGE_APPEALS,
            CAN_MANAGE_AI_MODELS,
            CAN_VIEW_SYSTEM_HEALTH,
            CAN_MANAGE_SYSTEM_CONFIG,
        ],
        UserRole.SUPER_ADMIN: [
            CAN_LOGIN,
            CAN_VIEW_DASHBOARD,
            CAN_ANALYZE_EMAIL,
            CAN_VIEW_PROFILE,
            CAN_UPDATE_PROFILE,
            CAN_SUBMIT_APPEALS,
            CAN_MANAGE_BLACKLIST,
            CAN_MANAGE_WHITELIST,
            CAN_VIEW_SECURITY_EVENTS,
            CAN_MANAGE_USERS,
            CAN_VIEW_AUDIT_LOGS,
            CAN_MANAGE_APPEALS,
            CAN_MANAGE_AI_MODELS,
            CAN_VIEW_SYSTEM_HEALTH,
            CAN_MANAGE_SYSTEM_CONFIG,
            CAN_MANAGE_ROLES,
            CAN_DELETE_USERS,
            CAN_VIEW_ALL_DATA,
        ]
    }


def has_permission(user: User, permission: str) -> bool:
    """Check if user has specific permission"""
    if not user or not user.is_active:
        return False
    
    user_permissions = RolePermissions.ROLE_PERMISSIONS.get(user.role, [])
    return permission in user_permissions


def has_any_permission(user: User, permissions: List[str]) -> bool:
    """Check if user has any of the specified permissions"""
    return any(has_permission(user, perm) for perm in permissions)


def has_all_permissions(user: User, permissions: List[str]) -> bool:
    """Check if user has all of the specified permissions"""
    return all(has_permission(user, perm) for perm in permissions)


def require_permission(permission: str):
    """Decorator to require specific permission"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Extract user from kwargs or get from dependency
            user = kwargs.get('current_user')
            if not user:
                # Try to get user from function signature
                import inspect
                sig = inspect.signature(func)
                for param_name, param in sig.parameters.items():
                    if param.annotation == User:
                        user = kwargs.get(param_name)
                        break
            
            if not user:
                raise PermissionError("Authentication required")
            
            if not has_permission(user, permission):
                raise PermissionError(f"Permission '{permission}' required")
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator


def require_role(roles: Union[UserRole, List[UserRole]]):
    """Decorator to require specific role(s)"""
    if isinstance(roles, UserRole):
        roles = [roles]
    
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Extract user from kwargs
            user = kwargs.get('current_user')
            if not user:
                # Try to get user from function signature
                import inspect
                sig = inspect.signature(func)
                for param_name, param in sig.parameters.items():
                    if param.annotation == User:
                        user = kwargs.get(param_name)
                        break
            
            if not user:
                raise PermissionError("Authentication required")
            
            if user.role not in roles:
                role_names = [role.value for role in roles]
                raise PermissionError(f"Role {role_names} required")
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator


# Dependency functions for FastAPI
async def require_admin_role(current_user: User = Depends(get_current_user)) -> User:
    """Dependency to require admin role"""
    if current_user.role not in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
        raise PermissionError("Admin role required")
    return current_user


async def require_security_analyst_role(current_user: User = Depends(get_current_user)) -> User:
    """Dependency to require security analyst role or higher"""
    if current_user.role not in [UserRole.SECURITY_ANALYST, UserRole.ADMIN, UserRole.SUPER_ADMIN]:
        raise PermissionError("Security analyst role or higher required")
    return current_user


async def require_super_admin_role(current_user: User = Depends(get_current_user)) -> User:
    """Dependency to require super admin role"""
    if current_user.role != UserRole.SUPER_ADMIN:
        raise PermissionError("Super admin role required")
    return current_user


def check_resource_access(user: User, resource_user_id: Optional[int] = None) -> bool:
    """Check if user can access a specific resource"""
    # Super admin can access everything
    if user.role == UserRole.SUPER_ADMIN:
        return True
    
    # Admin can access most resources
    if user.role == UserRole.ADMIN:
        return True
    
    # Users can only access their own resources
    if resource_user_id is not None:
        return user.id == resource_user_id
    
    return False


class PermissionChecker:
    """Helper class for checking permissions"""
    
    def __init__(self, user: User):
        self.user = user
    
    def can(self, permission: str) -> bool:
        """Check if user has permission"""
        return has_permission(self.user, permission)
    
    def can_any(self, permissions: List[str]) -> bool:
        """Check if user has any of the permissions"""
        return has_any_permission(self.user, permissions)
    
    def can_all(self, permissions: List[str]) -> bool:
        """Check if user has all permissions"""
        return has_all_permissions(self.user, permissions)
    
    def is_role(self, role: UserRole) -> bool:
        """Check if user has specific role"""
        return self.user.role == role
    
    def is_admin(self) -> bool:
        """Check if user is admin or super admin"""
        return self.user.role in [UserRole.ADMIN, UserRole.SUPER_ADMIN]
    
    def is_security_analyst(self) -> bool:
        """Check if user is security analyst or higher"""
        return self.user.role in [UserRole.SECURITY_ANALYST, UserRole.ADMIN, UserRole.SUPER_ADMIN]
    
    def can_access_resource(self, resource_user_id: Optional[int] = None) -> bool:
        """Check if user can access specific resource"""
        return check_resource_access(self.user, resource_user_id)


def get_permission_checker(current_user: User = Depends(get_current_user)) -> PermissionChecker:
    """Dependency to get permission checker for current user"""
    return PermissionChecker(current_user)


# Audit logging for permission checks
async def log_permission_check(
    user: User,
    permission: str,
    granted: bool,
    resource: Optional[str] = None,
    db: AsyncSession = None
):
    """Log permission check for audit purposes"""
    # This would integrate with the audit logging system
    # For now, we'll just log to console in development
    import logging
    logger = logging.getLogger(__name__)
    
    log_message = f"Permission check: user={user.email}, permission={permission}, granted={granted}"
    if resource:
        log_message += f", resource={resource}"
    
    if granted:
        logger.info(log_message)
    else:
        logger.warning(log_message)
