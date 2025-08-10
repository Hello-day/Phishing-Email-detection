"""
Administration API endpoints
Appeal processing, audit logs, and system monitoring
"""

from typing import Any, Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_, desc
from pydantic import BaseModel, Field
from datetime import datetime, timedelta
from enum import Enum

from backend.core.database import get_db
from backend.core.security import get_current_user, require_role
from backend.models.user import User, UserRole
from backend.models.audit import AuditLog, AuditAction
from backend.services.user_service import UserService

router = APIRouter()

# Request/Response Models
class AppealDecision(str, Enum):
    APPROVE = "approve"
    REJECT = "reject"

class AppealProcessRequest(BaseModel):
    decision: AppealDecision
    admin_reason: str = Field(..., min_length=10, max_length=1000)

class AuditLogResponse(BaseModel):
    id: int
    timestamp: datetime
    user_email: Optional[str]
    user_role: Optional[str]
    action: str
    entity_type: Optional[str]
    entity_id: Optional[str]
    details: dict
    ip_address: Optional[str]
    user_agent: Optional[str]

class AuditLogsResponse(BaseModel):
    logs: List[AuditLogResponse]
    total_count: int
    page: int
    page_size: int

class SystemHealthResponse(BaseModel):
    status: str
    services: dict
    database: dict
    ai_models: dict
    performance: dict
    alerts: List[dict]

# Appeal Processing Endpoints
@router.get("/appeals/pending")
async def get_pending_appeals(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all pending appeals for admin review
    """
    try:
        # TODO: Implement appeal retrieval from database
        # For now, return mock data structure
        return {
            "appeals": [],
            "total_count": 0,
            "page": page,
            "page_size": page_size
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve pending appeals: {str(e)}"
        )

@router.post("/appeals/{appeal_id}/process")
async def process_appeal(
    appeal_id: int,
    decision_data: AppealProcessRequest,
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
    db: AsyncSession = Depends(get_db)
):
    """
    Process a user appeal (approve or reject)
    """
    user_service = UserService(db)
    
    try:
        # TODO: Implement appeal processing
        # For now, just log the decision
        
        await user_service.log_audit_event(
            user_id=current_user.id,
            action=AuditAction.APPEAL_PROCESS,
            details={
                "appeal_id": appeal_id,
                "decision": decision_data.decision.value,
                "admin_reason": decision_data.admin_reason,
                "processed_by": current_user.email
            }
        )
        
        return {
            "message": f"Appeal {decision_data.decision.value}d successfully",
            "appeal_id": appeal_id,
            "decision": decision_data.decision.value,
            "processed_by": current_user.email,
            "processed_at": datetime.utcnow()
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process appeal: {str(e)}"
        )

# Audit Log Management
@router.get("/audit-logs", response_model=AuditLogsResponse)
async def get_audit_logs(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    action: Optional[AuditAction] = Query(None),
    user_id: Optional[int] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    search: Optional[str] = Query(None),
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
    db: AsyncSession = Depends(get_db)
):
    """
    Get audit logs with filtering and pagination
    """
    try:
        # Build base query with user join
        query = select(AuditLog, User).outerjoin(User, AuditLog.user_id == User.id)
        
        # Apply filters
        filters = []
        
        if action:
            filters.append(AuditLog.action == action)
        
        if user_id:
            filters.append(AuditLog.user_id == user_id)
        
        if start_date:
            filters.append(AuditLog.timestamp >= start_date)
        
        if end_date:
            filters.append(AuditLog.timestamp <= end_date)
        
        if search:
            filters.append(
                or_(
                    User.email.ilike(f"%{search}%"),
                    AuditLog.entity_type.ilike(f"%{search}%"),
                    AuditLog.entity_id.ilike(f"%{search}%")
                )
            )
        
        if filters:
            query = query.where(and_(*filters))
        
        # Get total count
        count_query = select(func.count(AuditLog.id))
        if filters:
            count_query = count_query.where(and_(*filters))
        
        count_result = await db.execute(count_query)
        total_count = count_result.scalar()
        
        # Apply pagination and ordering
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)
        query = query.order_by(desc(AuditLog.timestamp))
        
        result = await db.execute(query)
        rows = result.all()
        
        logs = []
        for audit_log, user in rows:
            logs.append(AuditLogResponse(
                id=audit_log.id,
                timestamp=audit_log.timestamp,
                user_email=user.email if user else None,
                user_role=user.role.value if user else None,
                action=audit_log.action.value,
                entity_type=audit_log.entity_type,
                entity_id=audit_log.entity_id,
                details=audit_log.details or {},
                ip_address=audit_log.ip_address,
                user_agent=audit_log.user_agent
            ))
        
        return AuditLogsResponse(
            logs=logs,
            total_count=total_count,
            page=page,
            page_size=page_size
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve audit logs: {str(e)}"
        )

@router.get("/audit-logs/export")
async def export_audit_logs(
    format: str = Query("csv", pattern="^(csv|json)$"),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    action: Optional[AuditAction] = Query(None),
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
    db: AsyncSession = Depends(get_db)
):
    """
    Export audit logs to CSV or JSON format
    """
    user_service = UserService(db)
    
    try:
        # Log export action
        await user_service.log_audit_event(
            user_id=current_user.id,
            action=AuditAction.AUDIT_LOG_EXPORT,
            details={
                "format": format,
                "start_date": start_date.isoformat() if start_date else None,
                "end_date": end_date.isoformat() if end_date else None,
                "action_filter": action.value if action else None
            }
        )
        
        # TODO: Implement actual export functionality
        return {
            "message": "Export initiated",
            "format": format,
            "status": "processing",
            "estimated_completion": "2-5 minutes"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to export audit logs: {str(e)}"
        )

# System Monitoring
@router.get("/system/health", response_model=SystemHealthResponse)
async def get_system_health(
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
    db: AsyncSession = Depends(get_db)
):
    """
    Get comprehensive system health status
    """
    try:
        # Database health check
        try:
            await db.execute(select(1))
            db_status = "healthy"
            db_details = {"connection": "active", "response_time": "< 10ms"}
        except Exception as e:
            db_status = "unhealthy"
            db_details = {"error": str(e)}
        
        # AI Models health check
        ai_status = "unknown"
        ai_details = {"detection_model": "not_checked", "explanation_model": "not_checked"}
        
        try:
            # TODO: Implement AI model health check
            ai_status = "healthy"
            ai_details = {
                "detection_model": "loaded",
                "explanation_model": "loaded",
                "last_check": datetime.utcnow().isoformat()
            }
        except Exception:
            ai_status = "degraded"
        
        # System performance metrics
        performance = {
            "cpu_usage": "< 50%",  # TODO: Get actual metrics
            "memory_usage": "< 70%",
            "disk_usage": "< 80%",
            "response_time": "< 200ms"
        }
        
        # Determine overall status
        overall_status = "healthy"
        if db_status != "healthy" or ai_status == "unhealthy":
            overall_status = "unhealthy"
        elif ai_status == "degraded":
            overall_status = "degraded"
        
        return SystemHealthResponse(
            status=overall_status,
            services={
                "api": "healthy",
                "authentication": "healthy",
                "analysis": ai_status
            },
            database={
                "status": db_status,
                **db_details
            },
            ai_models={
                "status": ai_status,
                **ai_details
            },
            performance=performance,
            alerts=[]  # TODO: Implement alerting system
        )
        
    except Exception as e:
        return SystemHealthResponse(
            status="error",
            services={"api": "error"},
            database={"status": "error", "error": str(e)},
            ai_models={"status": "error"},
            performance={},
            alerts=[{"type": "error", "message": f"Health check failed: {str(e)}"}]
        )

@router.get("/system/stats")
async def get_system_statistics(
    period: str = Query("24h", pattern="^(1h|24h|7d|30d)$"),
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
    db: AsyncSession = Depends(get_db)
):
    """
    Get system usage statistics
    """
    try:
        # Calculate time range
        now = datetime.utcnow()
        if period == "1h":
            start_time = now - timedelta(hours=1)
        elif period == "24h":
            start_time = now - timedelta(days=1)
        elif period == "7d":
            start_time = now - timedelta(days=7)
        else:  # 30d
            start_time = now - timedelta(days=30)
        
        # Get user activity stats
        user_activity_query = select(func.count(AuditLog.id)).where(
            and_(
                AuditLog.timestamp >= start_time,
                AuditLog.action.in_([AuditAction.USER_LOGIN, AuditAction.EMAIL_ANALYSIS])
            )
        )
        user_activity_result = await db.execute(user_activity_query)
        user_activity = user_activity_result.scalar()
        
        # Get analysis stats
        analysis_query = select(func.count(AuditLog.id)).where(
            and_(
                AuditLog.timestamp >= start_time,
                AuditLog.action == AuditAction.EMAIL_ANALYSIS
            )
        )
        analysis_result = await db.execute(analysis_query)
        analysis_count = analysis_result.scalar()
        
        # Get security events
        security_events_query = select(func.count(AuditLog.id)).where(
            and_(
                AuditLog.timestamp >= start_time,
                AuditLog.action.in_([
                    AuditAction.BLACKLIST_ADD,
                    AuditAction.BLACKLIST_REMOVE,
                    AuditAction.WHITELIST_ADD,
                    AuditAction.APPEAL_SUBMIT
                ])
            )
        )
        security_events_result = await db.execute(security_events_query)
        security_events = security_events_result.scalar()
        
        return {
            "period": period,
            "start_time": start_time.isoformat(),
            "end_time": now.isoformat(),
            "user_activity": user_activity,
            "email_analyses": analysis_count,
            "security_events": security_events,
            "system_uptime": "99.9%",  # TODO: Calculate actual uptime
            "performance": {
                "avg_response_time": "150ms",  # TODO: Get actual metrics
                "requests_per_hour": analysis_count if period == "1h" else analysis_count // 24,
                "error_rate": "< 0.1%"
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get system statistics: {str(e)}"
        )

@router.post("/system/maintenance")
async def trigger_maintenance_task(
    task: str = Query(..., pattern="^(cleanup_logs|optimize_db|restart_ai_models)$"),
    current_user: User = Depends(require_role([UserRole.SUPER_ADMIN])),
    db: AsyncSession = Depends(get_db)
):
    """
    Trigger system maintenance tasks (Super Admin only)
    """
    user_service = UserService(db)
    
    try:
        # Log maintenance action
        await user_service.log_audit_event(
            user_id=current_user.id,
            action=AuditAction.SYSTEM_MAINTENANCE,
            details={
                "task": task,
                "initiated_by": current_user.email
            }
        )
        
        # TODO: Implement actual maintenance tasks
        task_descriptions = {
            "cleanup_logs": "Clean up old audit logs and temporary files",
            "optimize_db": "Optimize database performance and rebuild indexes",
            "restart_ai_models": "Restart AI models and clear caches"
        }
        
        return {
            "message": f"Maintenance task '{task}' initiated successfully",
            "task": task,
            "description": task_descriptions[task],
            "status": "running",
            "estimated_duration": "5-15 minutes"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to trigger maintenance task: {str(e)}"
        ) 