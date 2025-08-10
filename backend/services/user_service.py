"""
User service for user management operations
"""

from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from sqlalchemy.orm import selectinload
from datetime import datetime

from backend.models.user import User, UserRole, UserStatus, UserSession
from backend.core.security import SecurityUtils
from backend.core.logging import security_audit_logger


class UserService:
    """Service class for user management operations"""
    
    def __init__(self, db_session: AsyncSession):
        self.db = db_session
    
    async def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID"""
        try:
            result = await self.db.execute(
                select(User).where(User.id == user_id)
            )
            return result.scalar_one_or_none()
        except Exception as e:
            return None
    
    async def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email address"""
        try:
            result = await self.db.execute(
                select(User).where(User.email == email.lower())
            )
            return result.scalar_one_or_none()
        except Exception as e:
            return None
    
    async def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        try:
            result = await self.db.execute(
                select(User).where(User.username == username.lower())
            )
            return result.scalar_one_or_none()
        except Exception as e:
            return None
    
    async def create_user(
        self,
        email: str,
        username: str,
        password: str,
        first_name: str,
        last_name: str,
        role: UserRole = UserRole.USER,
        created_by: Optional[int] = None
    ) -> Optional[User]:
        """Create a new user"""
        try:
            # Check if user already exists
            existing_user = await self.get_user_by_email(email)
            if existing_user:
                return None
            
            existing_username = await self.get_user_by_username(username)
            if existing_username:
                return None
            
            # Hash password
            hashed_password = SecurityUtils.get_password_hash(password)
            
            # Create user
            user = User(
                email=email.lower(),
                username=username.lower(),
                hashed_password=hashed_password,
                first_name=first_name,
                last_name=last_name,
                role=role,
                created_by=created_by,
                verification_token=SecurityUtils.generate_secure_token()
            )
            
            self.db.add(user)
            await self.db.commit()
            await self.db.refresh(user)
            
            # Log user creation
            security_audit_logger.log_user_action(
                user_id=created_by or user.id,
                action="USER_CREATE",
                resource=f"USER_{user.id}",
                result="SUCCESS",
                extra_data={"created_user_email": email, "role": role.value}
            )
            
            return user
            
        except Exception as e:
            await self.db.rollback()
            return None
    
    async def update_user(
        self,
        user_id: int,
        updates: dict,
        updated_by: int
    ) -> Optional[User]:
        """Update user information"""
        try:
            user = await self.get_user_by_id(user_id)
            if not user:
                return None
            
            # Store old values for audit
            old_values = {}
            new_values = {}
            
            # Update allowed fields
            allowed_fields = [
                'first_name', 'last_name', 'department', 'phone', 
                'timezone', 'language', 'role', 'is_active', 'status'
            ]
            
            for field, value in updates.items():
                if field in allowed_fields and hasattr(user, field):
                    old_values[field] = getattr(user, field)
                    setattr(user, field, value)
                    new_values[field] = value
            
            user.last_modified_by = updated_by
            user.updated_at = datetime.utcnow()
            
            await self.db.commit()
            await self.db.refresh(user)
            
            # Log user update
            security_audit_logger.log_user_action(
                user_id=updated_by,
                action="USER_UPDATE",
                resource=f"USER_{user.id}",
                result="SUCCESS",
                extra_data={
                    "updated_user_email": user.email,
                    "old_values": old_values,
                    "new_values": new_values
                }
            )
            
            return user
            
        except Exception as e:
            await self.db.rollback()
            return None
    
    async def change_password(
        self,
        user_id: int,
        new_password: str,
        changed_by: int
    ) -> bool:
        """Change user password"""
        try:
            user = await self.get_user_by_id(user_id)
            if not user:
                return False
            
            # Hash new password
            hashed_password = SecurityUtils.get_password_hash(new_password)
            user.hashed_password = hashed_password
            user.last_modified_by = changed_by
            user.updated_at = datetime.utcnow()
            
            # Reset failed login attempts
            user.reset_failed_login_attempts()
            
            await self.db.commit()
            
            # Log password change
            security_audit_logger.log_user_action(
                user_id=changed_by,
                action="PASSWORD_CHANGE",
                resource=f"USER_{user.id}",
                result="SUCCESS",
                extra_data={"target_user_email": user.email}
            )
            
            return True
            
        except Exception as e:
            await self.db.rollback()
            return False
    
    async def deactivate_user(
        self,
        user_id: int,
        deactivated_by: int,
        reason: Optional[str] = None
    ) -> bool:
        """Deactivate a user account"""
        try:
            user = await self.get_user_by_id(user_id)
            if not user:
                return False
            
            user.is_active = False
            user.status = UserStatus.INACTIVE
            user.last_modified_by = deactivated_by
            user.updated_at = datetime.utcnow()
            
            await self.db.commit()
            
            # End all active sessions for this user
            await self._end_user_sessions(user_id, "ACCOUNT_DEACTIVATED")
            
            # Log user deactivation
            security_audit_logger.log_user_action(
                user_id=deactivated_by,
                action="USER_DEACTIVATE",
                resource=f"USER_{user.id}",
                result="SUCCESS",
                extra_data={
                    "deactivated_user_email": user.email,
                    "reason": reason
                }
            )
            
            return True
            
        except Exception as e:
            await self.db.rollback()
            return False
    
    async def get_users_list(
        self,
        skip: int = 0,
        limit: int = 100,
        role_filter: Optional[UserRole] = None,
        status_filter: Optional[UserStatus] = None,
        search: Optional[str] = None
    ) -> List[User]:
        """Get list of users with optional filtering"""
        try:
            query = select(User)
            
            # Apply filters
            if role_filter:
                query = query.where(User.role == role_filter)
            
            if status_filter:
                query = query.where(User.status == status_filter)
            
            if search:
                search_term = f"%{search.lower()}%"
                query = query.where(
                    (User.email.ilike(search_term)) |
                    (User.username.ilike(search_term)) |
                    (User.first_name.ilike(search_term)) |
                    (User.last_name.ilike(search_term))
                )
            
            # Apply pagination
            query = query.offset(skip).limit(limit)
            query = query.order_by(User.created_at.desc())
            
            result = await self.db.execute(query)
            return result.scalars().all()
            
        except Exception as e:
            return []
    
    async def create_user_session(
        self,
        user_id: int,
        session_token: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        expires_at: Optional[datetime] = None
    ) -> Optional[UserSession]:
        """Create a new user session"""
        try:
            if not expires_at:
                # Default session expiry (8 hours from now)
                from datetime import timedelta
                expires_at = datetime.utcnow() + timedelta(hours=8)
            
            session = UserSession(
                user_id=user_id,
                session_token=session_token,
                ip_address=ip_address,
                user_agent=user_agent,
                expires_at=expires_at
            )
            
            self.db.add(session)
            await self.db.commit()
            await self.db.refresh(session)
            
            return session
            
        except Exception as e:
            await self.db.rollback()
            return None
    
    async def get_user_session(self, session_token: str) -> Optional[UserSession]:
        """Get user session by token"""
        try:
            result = await self.db.execute(
                select(UserSession).where(
                    UserSession.session_token == session_token,
                    UserSession.is_active == True
                )
            )
            return result.scalar_one_or_none()
        except Exception as e:
            return None
    
    async def end_user_session(
        self,
        session_token: str,
        end_reason: str = "LOGOUT"
    ) -> bool:
        """End a user session"""
        try:
            session = await self.get_user_session(session_token)
            if not session:
                return False
            
            session.is_active = False
            session.ended_at = datetime.utcnow()
            session.end_reason = end_reason
            
            await self.db.commit()
            return True
            
        except Exception as e:
            await self.db.rollback()
            return False
    
    async def _end_user_sessions(
        self,
        user_id: int,
        end_reason: str = "ADMIN_ACTION"
    ) -> None:
        """End all active sessions for a user"""
        try:
            await self.db.execute(
                update(UserSession)
                .where(
                    UserSession.user_id == user_id,
                    UserSession.is_active == True
                )
                .values(
                    is_active=False,
                    ended_at=datetime.utcnow(),
                    end_reason=end_reason
                )
            )
            await self.db.commit()
        except Exception as e:
            await self.db.rollback()
    
    async def cleanup_expired_sessions(self) -> int:
        """Clean up expired sessions and return count of cleaned sessions"""
        try:
            # Mark expired sessions as inactive
            result = await self.db.execute(
                update(UserSession)
                .where(
                    UserSession.expires_at < datetime.utcnow(),
                    UserSession.is_active == True
                )
                .values(
                    is_active=False,
                    ended_at=datetime.utcnow(),
                    end_reason="EXPIRED"
                )
            )
            
            await self.db.commit()
            return result.rowcount
            
        except Exception as e:
            await self.db.rollback()
            return 0

    async def update_last_login(self, user_id: int) -> bool:
        """Update user's last login timestamp"""
        try:
            user = await self.get_user_by_id(user_id)
            if not user:
                return False

            user.last_login = datetime.utcnow()
            user.updated_at = datetime.utcnow()

            await self.db.commit()
            return True

        except Exception as e:
            await self.db.rollback()
            return False

    async def log_audit_event(
        self,
        user_id: int,
        action: str,
        details: Optional[dict] = None
    ) -> bool:
        """Log audit event for user action"""
        try:
            from backend.models.audit import AuditLog, AuditAction

            # Convert string action to enum if needed
            if isinstance(action, str):
                try:
                    action_enum = AuditAction(action)
                except ValueError:
                    # If action string doesn't match enum, use SYSTEM_ACCESS as default
                    action_enum = AuditAction.SYSTEM_ACCESS
            else:
                action_enum = action

            audit_log = AuditLog(
                user_id=user_id,
                action=action_enum,
                details=details or {},
                ip_address="127.0.0.1",  # TODO: Get actual IP from request
                user_agent="System"  # TODO: Get actual user agent
            )

            self.db.add(audit_log)
            await self.db.commit()
            return True

        except Exception as e:
            await self.db.rollback()
            return False

    async def create_password_reset_token(self, user_id: int) -> Optional[str]:
        """Create password reset token for user"""
        try:
            from backend.core.security import SecurityUtils

            user = await self.get_user_by_id(user_id)
            if not user:
                return None

            # Generate secure token
            reset_token = SecurityUtils.generate_secure_token()

            # Store token in user record (you might want a separate table for this)
            user.verification_token = reset_token
            user.updated_at = datetime.utcnow()

            await self.db.commit()
            return reset_token

        except Exception as e:
            await self.db.rollback()
            return None

    async def update_password(self, user_id: int, new_password: str) -> bool:
        """Update user password"""
        try:
            from backend.core.security import SecurityUtils

            user = await self.get_user_by_id(user_id)
            if not user:
                return False

            # Hash new password
            hashed_password = SecurityUtils.get_password_hash(new_password)

            user.hashed_password = hashed_password
            user.updated_at = datetime.utcnow()

            await self.db.commit()
            return True

        except Exception as e:
            await self.db.rollback()
            return False