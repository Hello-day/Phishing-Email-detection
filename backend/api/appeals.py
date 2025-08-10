"""
Appeals Management API
Handles user appeals for email analysis results and admin review workflow
"""

from typing import List, Optional
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, desc
from pydantic import BaseModel, Field

from backend.core.database import get_db
from backend.core.security import get_current_user
from backend.core.permissions import require_admin_role, get_permission_checker, PermissionChecker, RolePermissions
from backend.models.user import User
from backend.models.security import UserAppeal, AppealType, AppealStatus
from backend.models.audit import AuditLog, AuditAction
from backend.services.user_service import UserService

router = APIRouter(prefix="/appeals", tags=["appeals"])

# Request/Response Models
class AppealCreateRequest(BaseModel):
    appeal_type: str = Field(..., description="Appeal type: false_positive, false_negative, analysis_error, other")
    description: str = Field(..., min_length=10, max_length=2000, description="Detailed description of the appeal")
    email_content: Optional[str] = Field(None, max_length=10000, description="Relevant email content or analysis ID")
    domain: Optional[str] = Field(None, max_length=255, description="Related domain if applicable")
    ip_address: Optional[str] = Field(None, max_length=45, description="Related IP address if applicable")
    priority: str = Field(default="medium", description="Priority: low, medium, high, urgent")

class AppealUpdateRequest(BaseModel):
    admin_response: str = Field(..., min_length=10, max_length=2000, description="Admin response to the appeal")
    decision: str = Field(..., description="Decision: approved, rejected, needs_more_info")
    actions_taken: Optional[List[str]] = Field(None, description="List of actions taken")
    resolution_notes: Optional[str] = Field(None, max_length=1000, description="Additional resolution notes")

class AppealResponse(BaseModel):
    id: int
    user_id: int
    user_name: str
    user_email: str
    appeal_type: str
    description: str
    email_content: Optional[str]
    domain: Optional[str]
    ip_address: Optional[str]
    priority: str
    status: str
    submitted_at: datetime
    reviewed_at: Optional[datetime]
    resolved_at: Optional[datetime]
    admin_response: Optional[str]
    admin_decision: Optional[str]
    admin_name: Optional[str]
    actions_taken: Optional[List[str]]
    processing_time_hours: Optional[float]
    age_hours: float

    class Config:
        from_attributes = True

class AppealListResponse(BaseModel):
    appeals: List[AppealResponse]
    total: int
    page: int
    per_page: int

class AppealStatsResponse(BaseModel):
    pending: int
    in_review: int
    resolved: int
    rejected: int
    total: int
    avg_processing_time_hours: Optional[float]

# User Appeal Endpoints
@router.post("/", response_model=AppealResponse)
async def create_appeal(
    request: AppealCreateRequest,
    current_user: User = Depends(get_current_user),
    permissions: PermissionChecker = Depends(get_permission_checker),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new appeal (authenticated users)
    """
    # Check permissions
    if not permissions.can(RolePermissions.CAN_SUBMIT_APPEAL):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to submit appeals"
        )
    
    try:
        # Validate appeal type
        try:
            appeal_type_enum = AppealType(request.appeal_type)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid appeal type: {request.appeal_type}"
            )
        
        # Create new appeal
        new_appeal = UserAppeal(
            user_id=current_user.id,
            appeal_type=appeal_type_enum,
            description=request.description,
            email_content=request.email_content,
            domain=request.domain,
            ip_address=request.ip_address,
            priority=request.priority,
            status=AppealStatus.PENDING
        )
        
        db.add(new_appeal)
        await db.commit()
        await db.refresh(new_appeal)
        
        # Log audit event
        user_service = UserService(db)
        await user_service.log_audit_event(
            user_id=current_user.id,
            action=AuditAction.APPEAL_SUBMIT,
            details={
                "appeal_id": new_appeal.id,
                "appeal_type": request.appeal_type,
                "target": new_appeal.target,
                "priority": request.priority
            }
        )
        
        return AppealResponse(
            id=new_appeal.id,
            user_id=new_appeal.user_id,
            user_name=f"{current_user.first_name} {current_user.last_name}",
            user_email=current_user.email,
            appeal_type=new_appeal.appeal_type.value,
            description=new_appeal.description,
            email_content=new_appeal.email_content,
            domain=new_appeal.domain,
            ip_address=new_appeal.ip_address,
            priority=new_appeal.priority,
            status=new_appeal.status.value,
            submitted_at=new_appeal.submitted_at,
            reviewed_at=new_appeal.reviewed_at,
            resolved_at=new_appeal.resolved_at,
            admin_response=new_appeal.admin_response,
            admin_decision=new_appeal.admin_decision,
            admin_name=None,
            actions_taken=new_appeal.actions_taken,
            processing_time_hours=new_appeal.processing_time_hours,
            age_hours=new_appeal.age_hours
        )
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create appeal: {str(e)}"
        )

@router.get("/my", response_model=List[AppealResponse])
async def get_my_appeals(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get current user's appeals
    """
    try:
        query = select(UserAppeal).where(UserAppeal.user_id == current_user.id)
        query = query.order_by(desc(UserAppeal.submitted_at))
        
        result = await db.execute(query)
        appeals = result.scalars().all()
        
        return [
            AppealResponse(
                id=appeal.id,
                user_id=appeal.user_id,
                user_name=f"{current_user.first_name} {current_user.last_name}",
                user_email=current_user.email,
                appeal_type=appeal.appeal_type.value,
                description=appeal.description,
                email_content=appeal.email_content,
                domain=appeal.domain,
                ip_address=appeal.ip_address,
                priority=appeal.priority,
                status=appeal.status.value,
                submitted_at=appeal.submitted_at,
                reviewed_at=appeal.reviewed_at,
                resolved_at=appeal.resolved_at,
                admin_response=appeal.admin_response,
                admin_decision=appeal.admin_decision,
                admin_name=appeal.assigned_to.first_name + " " + appeal.assigned_to.last_name if appeal.assigned_to else None,
                actions_taken=appeal.actions_taken,
                processing_time_hours=appeal.processing_time_hours,
                age_hours=appeal.age_hours
            )
            for appeal in appeals
        ]
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve appeals: {str(e)}"
        )

@router.delete("/{appeal_id}")
async def cancel_appeal(
    appeal_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Cancel a pending appeal (user can only cancel their own pending appeals)
    """
    try:
        # Get the appeal
        query = select(UserAppeal).where(
            and_(
                UserAppeal.id == appeal_id,
                UserAppeal.user_id == current_user.id,
                UserAppeal.status == AppealStatus.PENDING
            )
        )
        result = await db.execute(query)
        appeal = result.scalar_one_or_none()
        
        if not appeal:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Appeal not found or cannot be cancelled"
            )
        
        # Delete the appeal
        await db.delete(appeal)
        await db.commit()
        
        # Log audit event
        user_service = UserService(db)
        await user_service.log_audit_event(
            user_id=current_user.id,
            action=AuditAction.APPEAL_CANCEL,
            details={
                "appeal_id": appeal_id,
                "appeal_type": appeal.appeal_type.value,
                "target": appeal.target
            }
        )
        
        return {"message": "Appeal cancelled successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to cancel appeal: {str(e)}"
        )

# Admin Appeal Management Endpoints
@router.get("/admin/all", response_model=AppealListResponse)
async def get_all_appeals(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    status_filter: Optional[str] = Query(None),
    appeal_type: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    current_user: User = Depends(require_admin_role),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all appeals with filtering and pagination (Admin only)
    """
    try:
        # Build base query with user information
        query = select(UserAppeal).join(User, UserAppeal.user_id == User.id)
        
        # Apply filters
        if status_filter:
            try:
                status_enum = AppealStatus(status_filter)
                query = query.where(UserAppeal.status == status_enum)
            except ValueError:
                pass
        
        if appeal_type:
            try:
                type_enum = AppealType(appeal_type)
                query = query.where(UserAppeal.appeal_type == type_enum)
            except ValueError:
                pass
        
        if priority:
            query = query.where(UserAppeal.priority == priority)
        
        if search:
            query = query.where(
                or_(
                    UserAppeal.description.ilike(f"%{search}%"),
                    UserAppeal.domain.ilike(f"%{search}%"),
                    UserAppeal.ip_address.ilike(f"%{search}%"),
                    User.email.ilike(f"%{search}%"),
                    User.first_name.ilike(f"%{search}%"),
                    User.last_name.ilike(f"%{search}%")
                )
            )
        
        # Get total count
        count_query = select(func.count(UserAppeal.id))
        if status_filter or appeal_type or priority or search:
            # Apply same filters to count query
            count_query = count_query.select_from(query.subquery())
        
        count_result = await db.execute(count_query)
        total = count_result.scalar()
        
        # Apply pagination and ordering
        offset = (page - 1) * per_page
        query = query.offset(offset).limit(per_page)
        query = query.order_by(desc(UserAppeal.submitted_at))
        
        result = await db.execute(query)
        appeals = result.scalars().all()
        
        # Convert to response format
        appeal_responses = []
        for appeal in appeals:
            # Get user info
            user_query = select(User).where(User.id == appeal.user_id)
            user_result = await db.execute(user_query)
            user = user_result.scalar_one()
            
            # Get admin info if assigned
            admin_name = None
            if appeal.assigned_to_user_id:
                admin_query = select(User).where(User.id == appeal.assigned_to_user_id)
                admin_result = await db.execute(admin_query)
                admin = admin_result.scalar_one_or_none()
                if admin:
                    admin_name = f"{admin.first_name} {admin.last_name}"
            
            appeal_responses.append(AppealResponse(
                id=appeal.id,
                user_id=appeal.user_id,
                user_name=f"{user.first_name} {user.last_name}",
                user_email=user.email,
                appeal_type=appeal.appeal_type.value,
                description=appeal.description,
                email_content=appeal.email_content,
                domain=appeal.domain,
                ip_address=appeal.ip_address,
                priority=appeal.priority,
                status=appeal.status.value,
                submitted_at=appeal.submitted_at,
                reviewed_at=appeal.reviewed_at,
                resolved_at=appeal.resolved_at,
                admin_response=appeal.admin_response,
                admin_decision=appeal.admin_decision,
                admin_name=admin_name,
                actions_taken=appeal.actions_taken,
                processing_time_hours=appeal.processing_time_hours,
                age_hours=appeal.age_hours
            ))
        
        return AppealListResponse(
            appeals=appeal_responses,
            total=total,
            page=page,
            per_page=per_page
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve appeals: {str(e)}"
        )

@router.put("/admin/{appeal_id}/assign")
async def assign_appeal(
    appeal_id: int,
    current_user: User = Depends(require_admin_role),
    db: AsyncSession = Depends(get_db)
):
    """
    Assign appeal to current admin for review
    """
    try:
        # Get the appeal
        query = select(UserAppeal).where(UserAppeal.id == appeal_id)
        result = await db.execute(query)
        appeal = result.scalar_one_or_none()

        if not appeal:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Appeal not found"
            )

        if appeal.status != AppealStatus.PENDING:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Appeal is not in pending status"
            )

        # Assign to current admin
        appeal.assign_to_admin(current_user.id)
        await db.commit()

        # Log audit event
        user_service = UserService(db)
        await user_service.log_audit_event(
            user_id=current_user.id,
            action=AuditAction.APPEAL_ASSIGN,
            details={
                "appeal_id": appeal_id,
                "assigned_to": current_user.email
            }
        )

        return {"message": "Appeal assigned successfully"}

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to assign appeal: {str(e)}"
        )

@router.put("/admin/{appeal_id}/resolve")
async def resolve_appeal(
    appeal_id: int,
    request: AppealUpdateRequest,
    current_user: User = Depends(require_admin_role),
    db: AsyncSession = Depends(get_db)
):
    """
    Resolve an appeal with admin decision
    """
    try:
        # Get the appeal
        query = select(UserAppeal).where(UserAppeal.id == appeal_id)
        result = await db.execute(query)
        appeal = result.scalar_one_or_none()

        if not appeal:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Appeal not found"
            )

        if appeal.status not in [AppealStatus.PENDING, AppealStatus.IN_REVIEW]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Appeal cannot be resolved in current status"
            )

        # Resolve the appeal
        appeal.resolve(
            admin_response=request.admin_response,
            decision=request.decision,
            admin_user_id=current_user.id,
            actions_taken=request.actions_taken
        )

        if request.resolution_notes:
            appeal.resolution_notes = request.resolution_notes

        await db.commit()

        # Log audit event
        user_service = UserService(db)
        await user_service.log_audit_event(
            user_id=current_user.id,
            action=AuditAction.APPEAL_RESOLVE,
            details={
                "appeal_id": appeal_id,
                "decision": request.decision,
                "actions_taken": request.actions_taken or []
            }
        )

        return {"message": "Appeal resolved successfully"}

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to resolve appeal: {str(e)}"
        )

class RejectAppealRequest(BaseModel):
    admin_response: str = Field(..., min_length=10, max_length=2000, description="Reason for rejection")

@router.put("/admin/{appeal_id}/reject")
async def reject_appeal(
    appeal_id: int,
    request: RejectAppealRequest,
    current_user: User = Depends(require_admin_role),
    db: AsyncSession = Depends(get_db)
):
    """
    Reject an appeal with reason
    """
    try:
        # Get the appeal
        query = select(UserAppeal).where(UserAppeal.id == appeal_id)
        result = await db.execute(query)
        appeal = result.scalar_one_or_none()

        if not appeal:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Appeal not found"
            )

        if appeal.status not in [AppealStatus.PENDING, AppealStatus.IN_REVIEW]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Appeal cannot be rejected in current status"
            )

        # Reject the appeal
        appeal.reject(request.admin_response, current_user.id)
        await db.commit()

        # Log audit event
        user_service = UserService(db)
        await user_service.log_audit_event(
            user_id=current_user.id,
            action=AuditAction.APPEAL_REJECT,
            details={
                "appeal_id": appeal_id,
                "reason": request.admin_response
            }
        )

        return {"message": "Appeal rejected successfully"}

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reject appeal: {str(e)}"
        )

@router.get("/admin/stats", response_model=AppealStatsResponse)
async def get_appeal_stats(
    current_user: User = Depends(require_admin_role),
    db: AsyncSession = Depends(get_db)
):
    """
    Get appeal statistics for admin dashboard
    """
    try:
        # Count appeals by status
        pending_query = select(func.count(UserAppeal.id)).where(UserAppeal.status == AppealStatus.PENDING)
        pending_result = await db.execute(pending_query)
        pending = pending_result.scalar()

        in_review_query = select(func.count(UserAppeal.id)).where(UserAppeal.status == AppealStatus.IN_REVIEW)
        in_review_result = await db.execute(in_review_query)
        in_review = in_review_result.scalar()

        resolved_query = select(func.count(UserAppeal.id)).where(UserAppeal.status == AppealStatus.RESOLVED)
        resolved_result = await db.execute(resolved_query)
        resolved = resolved_result.scalar()

        rejected_query = select(func.count(UserAppeal.id)).where(UserAppeal.status == AppealStatus.REJECTED)
        rejected_result = await db.execute(rejected_query)
        rejected = rejected_result.scalar()

        total = pending + in_review + resolved + rejected

        # Calculate average processing time for resolved appeals
        avg_time_query = select(func.avg(
            func.extract('epoch', UserAppeal.resolved_at - UserAppeal.submitted_at) / 3600.0
        )).where(
            and_(
                UserAppeal.status == AppealStatus.RESOLVED,
                UserAppeal.resolved_at.isnot(None)
            )
        )
        avg_time_result = await db.execute(avg_time_query)
        avg_processing_time = avg_time_result.scalar()

        return AppealStatsResponse(
            pending=pending,
            in_review=in_review,
            resolved=resolved,
            rejected=rejected,
            total=total,
            avg_processing_time_hours=float(avg_processing_time) if avg_processing_time else None
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve appeal stats: {str(e)}"
        )
