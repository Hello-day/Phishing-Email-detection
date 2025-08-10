"""
Audit Logs API
Provides access to system audit logs for administrators
"""

from typing import List, Optional
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, desc, text
from pydantic import BaseModel, Field

from backend.core.database import get_db
from backend.core.security import get_current_user
from backend.core.permissions import require_admin_role
from backend.models.user import User
from backend.models.audit import AuditLog, AuditAction

router = APIRouter(prefix="/audit", tags=["audit"])

# Response Models
class AuditLogResponse(BaseModel):
    id: int
    user_id: Optional[int]
    user_name: Optional[str]
    user_email: Optional[str]
    action: str
    resource_type: Optional[str]
    resource_id: Optional[str]
    ip_address: Optional[str]
    user_agent: Optional[str]
    details: Optional[dict]
    timestamp: datetime
    status: str

    class Config:
        from_attributes = True

class AuditLogListResponse(BaseModel):
    logs: List[AuditLogResponse]
    total: int
    page: int
    per_page: int

class AuditStatsResponse(BaseModel):
    today_events: int
    user_activities: int
    security_events: int
    failed_logins: int
    total_events: int
    top_actions: List[dict]
    recent_users: List[dict]

@router.get("/logs", response_model=AuditLogListResponse)
async def get_audit_logs(
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=200),
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
    action: Optional[str] = Query(None, description="Filter by action"),
    user_id: Optional[int] = Query(None, description="Filter by user ID"),
    user_search: Optional[str] = Query(None, description="Search users by name or email"),
    resource_type: Optional[str] = Query(None, description="Filter by resource type"),
    status: Optional[str] = Query(None, description="Filter by status (success/failed)"),
    ip_address: Optional[str] = Query(None, description="Filter by IP address"),
    current_user: User = Depends(require_admin_role),
    db: AsyncSession = Depends(get_db)
):
    """
    Get audit logs with filtering and pagination (Admin only)
    """
    try:
        # Build base query with user information
        query = select(AuditLog).outerjoin(User, AuditLog.user_id == User.id)
        
        # Apply date filters
        if start_date:
            try:
                start_dt = datetime.strptime(start_date, "%Y-%m-%d")
                query = query.where(AuditLog.timestamp >= start_dt)
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid start_date format. Use YYYY-MM-DD"
                )
        
        if end_date:
            try:
                end_dt = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1)
                query = query.where(AuditLog.timestamp < end_dt)
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid end_date format. Use YYYY-MM-DD"
                )
        
        # Apply other filters
        if action:
            query = query.where(AuditLog.action == action)
        
        if user_id:
            query = query.where(AuditLog.user_id == user_id)
        
        if user_search:
            query = query.where(
                or_(
                    User.email.ilike(f"%{user_search}%"),
                    User.first_name.ilike(f"%{user_search}%"),
                    User.last_name.ilike(f"%{user_search}%")
                )
            )
        
        if resource_type:
            query = query.where(AuditLog.resource_type == resource_type)
        
        if status:
            query = query.where(AuditLog.status == status)
        
        if ip_address:
            query = query.where(AuditLog.ip_address.ilike(f"%{ip_address}%"))
        
        # Get total count
        count_query = select(func.count(AuditLog.id))
        # Apply same filters to count query
        if any([start_date, end_date, action, user_id, user_search, resource_type, status, ip_address]):
            count_query = count_query.select_from(query.subquery())
        
        count_result = await db.execute(count_query)
        total = count_result.scalar()
        
        # Apply pagination and ordering
        offset = (page - 1) * per_page
        query = query.offset(offset).limit(per_page)
        query = query.order_by(desc(AuditLog.timestamp))
        
        result = await db.execute(query)
        logs = result.scalars().all()
        
        # Convert to response format
        log_responses = []
        for log in logs:
            # Get user info if available
            user_name = None
            user_email = None
            if log.user_id:
                user_query = select(User).where(User.id == log.user_id)
                user_result = await db.execute(user_query)
                user = user_result.scalar_one_or_none()
                if user:
                    user_name = f"{user.first_name} {user.last_name}"
                    user_email = user.email
            
            log_responses.append(AuditLogResponse(
                id=log.id,
                user_id=log.user_id,
                user_name=user_name,
                user_email=user_email,
                action=log.action,
                resource_type=log.resource_type,
                resource_id=log.resource_id,
                ip_address=log.ip_address,
                user_agent=log.user_agent,
                details=log.details,
                timestamp=log.timestamp,
                status=log.status
            ))
        
        return AuditLogListResponse(
            logs=log_responses,
            total=total,
            page=page,
            per_page=per_page
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve audit logs: {str(e)}"
        )

@router.get("/stats", response_model=AuditStatsResponse)
async def get_audit_stats(
    current_user: User = Depends(require_admin_role),
    db: AsyncSession = Depends(get_db)
):
    """
    Get audit statistics for admin dashboard
    """
    try:
        # Get today's date range
        today = datetime.now().date()
        today_start = datetime.combine(today, datetime.min.time())
        today_end = datetime.combine(today, datetime.max.time())
        
        # Count today's events
        today_query = select(func.count(AuditLog.id)).where(
            and_(
                AuditLog.timestamp >= today_start,
                AuditLog.timestamp <= today_end
            )
        )
        today_result = await db.execute(today_query)
        today_events = today_result.scalar()
        
        # Count user activities (login, logout, profile updates)
        user_activities_query = select(func.count(AuditLog.id)).where(
            and_(
                AuditLog.action.in_([
                    AuditAction.LOGIN.value,
                    AuditAction.LOGOUT.value,
                    AuditAction.PROFILE_UPDATE.value,
                    AuditAction.PASSWORD_CHANGE.value
                ]),
                AuditLog.timestamp >= today_start,
                AuditLog.timestamp <= today_end
            )
        )
        user_activities_result = await db.execute(user_activities_query)
        user_activities = user_activities_result.scalar()
        
        # Count security events
        security_events_query = select(func.count(AuditLog.id)).where(
            and_(
                AuditLog.action.in_([
                    AuditAction.THREAT_ADD.value,
                    AuditAction.THREAT_REMOVE.value,
                    AuditAction.WHITELIST_ADD.value,
                    AuditAction.WHITELIST_REMOVE.value,
                    AuditAction.EMAIL_ANALYSIS.value
                ]),
                AuditLog.timestamp >= today_start,
                AuditLog.timestamp <= today_end
            )
        )
        security_events_result = await db.execute(security_events_query)
        security_events = security_events_result.scalar()
        
        # Count failed logins
        failed_logins_query = select(func.count(AuditLog.id)).where(
            and_(
                AuditLog.action == AuditAction.FAILED_LOGIN.value,
                AuditLog.timestamp >= today_start,
                AuditLog.timestamp <= today_end
            )
        )
        failed_logins_result = await db.execute(failed_logins_query)
        failed_logins = failed_logins_result.scalar()
        
        # Get total events count
        total_query = select(func.count(AuditLog.id))
        total_result = await db.execute(total_query)
        total_events = total_result.scalar()
        
        # Get top actions (last 7 days)
        week_ago = datetime.now() - timedelta(days=7)
        top_actions_query = select(
            AuditLog.action,
            func.count(AuditLog.id).label('count')
        ).where(
            AuditLog.timestamp >= week_ago
        ).group_by(AuditLog.action).order_by(desc('count')).limit(5)
        
        top_actions_result = await db.execute(top_actions_query)
        top_actions = [
            {"action": row.action, "count": row.count}
            for row in top_actions_result
        ]
        
        # Get recent active users (last 24 hours)
        yesterday = datetime.now() - timedelta(days=1)
        recent_users_query = select(
            User.id,
            User.first_name,
            User.last_name,
            User.email,
            func.count(AuditLog.id).label('activity_count'),
            func.max(AuditLog.timestamp).label('last_activity')
        ).join(
            AuditLog, User.id == AuditLog.user_id
        ).where(
            AuditLog.timestamp >= yesterday
        ).group_by(
            User.id, User.first_name, User.last_name, User.email
        ).order_by(desc('activity_count')).limit(5)
        
        recent_users_result = await db.execute(recent_users_query)
        recent_users = [
            {
                "user_id": row.id,
                "name": f"{row.first_name} {row.last_name}",
                "email": row.email,
                "activity_count": row.activity_count,
                "last_activity": row.last_activity.isoformat()
            }
            for row in recent_users_result
        ]
        
        return AuditStatsResponse(
            today_events=today_events,
            user_activities=user_activities,
            security_events=security_events,
            failed_logins=failed_logins,
            total_events=total_events,
            top_actions=top_actions,
            recent_users=recent_users
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve audit stats: {str(e)}"
        )

@router.get("/actions")
async def get_available_actions(
    current_user: User = Depends(require_admin_role)
):
    """
    Get list of available audit actions for filtering
    """
    return {
        "actions": [action.value for action in AuditAction]
    }

@router.delete("/logs/cleanup")
async def cleanup_old_logs(
    days: int = Query(90, ge=30, le=365, description="Delete logs older than this many days"),
    current_user: User = Depends(require_admin_role),
    db: AsyncSession = Depends(get_db)
):
    """
    Clean up old audit logs (Admin only)
    """
    try:
        cutoff_date = datetime.now() - timedelta(days=days)
        
        # Count logs to be deleted
        count_query = select(func.count(AuditLog.id)).where(AuditLog.timestamp < cutoff_date)
        count_result = await db.execute(count_query)
        count_to_delete = count_result.scalar()
        
        if count_to_delete == 0:
            return {"message": f"No logs older than {days} days found"}
        
        # Delete old logs
        delete_query = text("DELETE FROM audit_logs WHERE timestamp < :cutoff_date")
        await db.execute(delete_query, {"cutoff_date": cutoff_date})
        await db.commit()
        
        return {
            "message": f"Successfully deleted {count_to_delete} audit logs older than {days} days",
            "deleted_count": count_to_delete
        }
        
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to cleanup audit logs: {str(e)}"
        )
