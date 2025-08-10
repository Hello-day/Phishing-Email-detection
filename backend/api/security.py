"""
Security Management API endpoints
Blacklist/Whitelist management and user appeals
"""

from typing import Any, Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from pydantic import BaseModel, Field
from enum import Enum

from backend.core.database import get_db
from backend.core.security import get_current_user, require_role
from backend.core.permissions import require_admin_role, require_security_analyst_role, get_permission_checker, PermissionChecker, RolePermissions
from backend.models.user import User, UserRole
from backend.models.security import ThreatEntry, WhitelistEntry, ThreatLevel, UserAppeal, AppealType, AppealStatus
from backend.models.audit import AuditAction
from backend.services.user_service import UserService
from backend.services.user_service import UserService
from backend.models.audit import AuditAction

router = APIRouter()

# Request/Response Models

class ThreatEntryRequest(BaseModel):
    value: str = Field(..., min_length=1, max_length=255, description="Domain, IP, or email address")
    entry_type: str = Field(..., description="Type: domain, ip, or email")
    threat_level: str = Field(default="medium", description="Threat level: low, medium, high, critical")
    description: Optional[str] = Field(None, max_length=500, description="Description of the threat")
    source: Optional[str] = Field(None, max_length=100, description="Source of the threat information")

class WhitelistEntryRequest(BaseModel):
    value: str = Field(..., min_length=1, max_length=255, description="Domain, IP, or email address")
    entry_type: str = Field(..., description="Type: domain, ip, or email")
    trust_level: str = Field(default="medium", description="Trust level: low, medium, high, verified")
    description: Optional[str] = Field(None, max_length=500, description="Description of the trusted source")
    source: Optional[str] = Field(None, max_length=100, description="Source of the trust information")

class AppealRequest(BaseModel):
    appeal_type: str = Field(..., description="Appeal type: false_positive, false_negative, analysis_error, other")
    description: str = Field(..., min_length=10, max_length=2000, description="Detailed description of the appeal")
    email_content: Optional[str] = Field(None, max_length=10000, description="Relevant email content or analysis ID")
    domain: Optional[str] = Field(None, max_length=255, description="Related domain if applicable")
    ip_address: Optional[str] = Field(None, max_length=45, description="Related IP address if applicable")
    priority: str = Field(default="medium", description="Priority: low, medium, high, urgent")

class AppealResponse(BaseModel):
    admin_response: str = Field(..., min_length=10, max_length=2000, description="Admin response to the appeal")
    decision: str = Field(..., description="Decision: approved, rejected, needs_more_info")
    actions_taken: Optional[List[str]] = Field(None, description="List of actions taken")
    resolution_notes: Optional[str] = Field(None, max_length=1000, description="Additional resolution notes")

class ThreatEntryResponse(BaseModel):
    id: int
    domain: str
    ip_address: Optional[str]
    threat_level: str
    attack_count: int
    first_detected: Any
    last_updated: Any
    ai_analysis_summary: Optional[str]
    cross_validation: dict = {}
    added_by: str

class WhitelistEntryResponse(BaseModel):
    id: int
    domain: str
    ip_address: Optional[str]
    added_by: str
    added_date: Any
    reason: str
    approved_by: Optional[str]
    approval_date: Optional[Any]

class AppealRequest(BaseModel):
    domain: str = Field(..., min_length=3, max_length=255)
    appeal_type: AppealType
    reason: str = Field(..., min_length=10, max_length=1000)

class AppealResponse(BaseModel):
    id: int
    domain: str
    appeal_type: str
    reason: str
    status: str
    submitted_at: Any
    processed_at: Optional[Any]
    processed_by: Optional[str]
    admin_decision: Optional[str]
    admin_reason: Optional[str]

class BlacklistAddRequest(BaseModel):
    domain: str = Field(..., min_length=3, max_length=255)
    ip_address: Optional[str] = None
    threat_level: ThreatLevel
    reason: str = Field(..., min_length=10, max_length=500)
    ai_analysis_summary: Optional[str] = None

# Paginated Response Models
class ThreatListResponse(BaseModel):
    entries: List[ThreatEntryResponse]
    total: int
    page: int
    page_size: int

class WhitelistListResponse(BaseModel):
    entries: List[WhitelistEntryResponse]
    total: int
    page: int
    page_size: int

# Blacklist Management Endpoints
@router.get("/blacklist", response_model=ThreatListResponse)
async def get_blacklist(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None),
    threat_level: Optional[ThreatLevel] = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get blacklist entries with pagination and filtering
    """
    try:
        # Build base query
        base_query = select(ThreatEntry)

        # Apply filters
        if search:
            base_query = base_query.where(
                or_(
                    ThreatEntry.value.ilike(f"%{search}%"),
                    ThreatEntry.description.ilike(f"%{search}%")
                )
            )

        if threat_level:
            base_query = base_query.where(ThreatEntry.threat_level == threat_level)

        # Get total count
        count_query = select(func.count(ThreatEntry.id))
        if search or threat_level:
            count_query = count_query.select_from(base_query.subquery())

        count_result = await db.execute(count_query)
        total = count_result.scalar()

        # Apply pagination and ordering
        offset = (page - 1) * page_size
        query = base_query.offset(offset).limit(page_size)
        query = query.order_by(ThreatEntry.updated_at.desc())

        result = await db.execute(query)
        entries = result.scalars().all()

        # Convert to response format
        entry_responses = []
        for entry in entries:
            entry_responses.append(ThreatEntryResponse(
                id=entry.id,
                domain=entry.value if entry.entry_type == "domain" else "",
                ip_address=entry.value if entry.entry_type == "ip" else None,
                threat_level=entry.threat_level.value,
                attack_count=entry.block_count,
                first_detected=entry.created_at,
                last_updated=entry.updated_at,
                ai_analysis_summary=entry.description,
                cross_validation={},
                added_by=f"User {entry.created_by_user_id}" if entry.created_by_user_id else "System"
            ))

        return ThreatListResponse(
            entries=entry_responses,
            total=total,
            page=page,
            page_size=page_size
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve blacklist: {str(e)}"
        )

@router.post("/blacklist", response_model=ThreatEntryResponse)
async def add_blacklist_entry(
    request: BlacklistAddRequest,
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
    db: AsyncSession = Depends(get_db)
):
    """
    Add new entry to blacklist (Admin only)
    """
    user_service = UserService(db)
    
    try:
        # Check if entry already exists
        existing_query = select(ThreatEntry).where(
            and_(
                ThreatEntry.domain == request.domain,
                ThreatEntry.ip_address == request.ip_address
            )
        )
        result = await db.execute(existing_query)
        existing_entry = result.scalar_one_or_none()
        
        if existing_entry:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Entry already exists in blacklist"
            )
        
        # Create new threat entry
        new_entry = ThreatEntry(
            domain=request.domain,
            ip_address=request.ip_address,
            threat_level=request.threat_level,
            attack_count=1,
            ai_analysis_summary=request.ai_analysis_summary,
            added_by="ADMIN_MANUAL",
            added_reason=request.reason
        )
        
        db.add(new_entry)
        await db.commit()
        await db.refresh(new_entry)
        
        # Log audit event
        await user_service.log_audit_event(
            user_id=current_user.id,
            action=AuditAction.BLACKLIST_ADD,
            details={
                "domain": request.domain,
                "ip_address": request.ip_address,
                "threat_level": request.threat_level.value,
                "reason": request.reason
            }
        )
        
        return ThreatEntryResponse(
            id=new_entry.id,
            domain=new_entry.domain,
            ip_address=new_entry.ip_address,
            threat_level=new_entry.threat_level.value,
            attack_count=new_entry.attack_count,
            first_detected=new_entry.first_detected,
            last_updated=new_entry.last_updated,
            ai_analysis_summary=new_entry.ai_analysis_summary,
            cross_validation=new_entry.cross_validation or {},
            added_by=new_entry.added_by
        )
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to add blacklist entry: {str(e)}"
        )

@router.delete("/blacklist/{entry_id}")
async def delete_blacklist_entry(
    entry_id: int,
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete blacklist entry (Admin only)
    """
    user_service = UserService(db)
    
    try:
        # Get entry to delete
        query = select(ThreatEntry).where(ThreatEntry.id == entry_id)
        result = await db.execute(query)
        entry = result.scalar_one_or_none()
        
        if not entry:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Blacklist entry not found"
            )
        
        # Store info for audit log
        entry_info = {
            "domain": entry.domain,
            "ip_address": entry.ip_address,
            "threat_level": entry.threat_level.value
        }
        
        # Delete entry
        await db.delete(entry)
        await db.commit()
        
        # Log audit event
        await user_service.log_audit_event(
            user_id=current_user.id,
            action=AuditAction.BLACKLIST_REMOVE,
            details=entry_info
        )
        
        return {"message": "Blacklist entry deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete blacklist entry: {str(e)}"
        )

@router.put("/blacklist/{entry_id}", response_model=ThreatEntryResponse)
async def update_blacklist_entry(
    entry_id: int,
    request: ThreatEntryRequest,
    current_user: User = Depends(require_security_analyst_role),
    db: AsyncSession = Depends(get_db)
):
    """
    Update a blacklist entry
    """
    try:
        # Get existing entry
        query = select(ThreatEntry).where(ThreatEntry.id == entry_id)
        result = await db.execute(query)
        entry = result.scalar_one_or_none()

        if not entry:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Blacklist entry not found"
            )

        # Update entry
        entry.value = request.value
        entry.entry_type = request.entry_type
        entry.threat_level = ThreatLevel(request.threat_level)
        entry.description = request.description
        entry.source = request.source
        entry.updated_at = datetime.utcnow()

        await db.commit()
        await db.refresh(entry)

        # Log audit event
        user_service = UserService(db)
        await user_service.log_audit_event(
            user_id=current_user.id,
            action=AuditAction.THREAT_UPDATE,
            details={
                "entry_id": entry_id,
                "value": request.value,
                "type": request.entry_type,
                "threat_level": request.threat_level
            }
        )

        return ThreatEntryResponse(
            id=entry.id,
            value=entry.value,
            entry_type=entry.entry_type,
            threat_level=entry.threat_level,
            description=entry.description,
            source=entry.source,
            is_active=entry.is_active,
            created_at=entry.created_at,
            updated_at=entry.updated_at,
            created_by_user_id=entry.created_by_user_id,
            block_count=entry.block_count
        )

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update blacklist entry: {str(e)}"
        )

@router.put("/blacklist/{entry_id}/status")
async def toggle_blacklist_entry_status(
    entry_id: int,
    current_user: User = Depends(require_security_analyst_role),
    db: AsyncSession = Depends(get_db)
):
    """
    Toggle blacklist entry active status
    """
    try:
        # Get existing entry
        query = select(ThreatEntry).where(ThreatEntry.id == entry_id)
        result = await db.execute(query)
        entry = result.scalar_one_or_none()

        if not entry:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Blacklist entry not found"
            )

        # Toggle status
        entry.is_active = not entry.is_active
        entry.updated_at = datetime.utcnow()

        await db.commit()

        # Log audit event
        user_service = UserService(db)
        await user_service.log_audit_event(
            user_id=current_user.id,
            action=AuditAction.THREAT_UPDATE,
            details={
                "entry_id": entry_id,
                "value": entry.value,
                "status_changed_to": "active" if entry.is_active else "inactive"
            }
        )

        return {
            "message": f"Blacklist entry {'activated' if entry.is_active else 'deactivated'} successfully",
            "is_active": entry.is_active
        }

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update blacklist entry status: {str(e)}"
        )

# Whitelist Management Endpoints
@router.get("/whitelist", response_model=WhitelistListResponse)
async def get_whitelist(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get whitelist entries with pagination and filtering
    """
    try:
        # Build base query
        base_query = select(WhitelistEntry)

        # Apply search filter
        if search:
            base_query = base_query.where(
                or_(
                    WhitelistEntry.value.ilike(f"%{search}%"),
                    WhitelistEntry.description.ilike(f"%{search}%")
                )
            )

        # Get total count
        count_query = select(func.count(WhitelistEntry.id))
        if search:
            count_query = count_query.select_from(base_query.subquery())

        count_result = await db.execute(count_query)
        total = count_result.scalar()

        # Apply pagination and ordering
        offset = (page - 1) * page_size
        query = base_query.offset(offset).limit(page_size)
        query = query.order_by(WhitelistEntry.updated_at.desc())

        result = await db.execute(query)
        entries = result.scalars().all()

        # Convert to response format
        entry_responses = []
        for entry in entries:
            entry_responses.append(WhitelistEntryResponse(
                id=entry.id,
                domain=entry.value if entry.entry_type == "domain" else "",
                ip_address=entry.value if entry.entry_type == "ip" else None,
                added_by=f"User {entry.created_by_user_id}" if entry.created_by_user_id else "System",
                added_date=entry.created_at,
                reason=entry.description or "No reason provided",
                approved_by=None,
                approval_date=None
            ))

        return WhitelistListResponse(
            entries=entry_responses,
            total=total,
            page=page,
            page_size=page_size
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve whitelist: {str(e)}"
        )

@router.post("/whitelist", response_model=WhitelistEntryResponse)
async def add_whitelist_entry(
    request: WhitelistEntryRequest,
    current_user: User = Depends(require_security_analyst_role),
    db: AsyncSession = Depends(get_db)
):
    """
    Add a new whitelist entry
    """
    try:
        # Check if entry already exists
        existing_query = select(WhitelistEntry).where(
            WhitelistEntry.value == request.value
        )
        existing_result = await db.execute(existing_query)
        existing_entry = existing_result.scalar_one_or_none()

        if existing_entry:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Entry '{request.value}' already exists in whitelist"
            )

        # Create new whitelist entry
        new_entry = WhitelistEntry(
            value=request.value,
            entry_type=request.entry_type,
            trust_level=request.trust_level,
            description=request.description,
            source=request.source,
            created_by_user_id=current_user.id,
            is_active=True
        )

        db.add(new_entry)
        await db.commit()
        await db.refresh(new_entry)

        # Log audit event
        user_service = UserService(db)
        await user_service.log_audit_event(
            user_id=current_user.id,
            action=AuditAction.WHITELIST_ADD,
            details={
                "entry_id": new_entry.id,
                "value": request.value,
                "type": request.entry_type,
                "trust_level": request.trust_level
            }
        )

        return WhitelistEntryResponse(
            id=new_entry.id,
            value=new_entry.value,
            entry_type=new_entry.entry_type,
            trust_level=new_entry.trust_level,
            description=new_entry.description,
            source=new_entry.source,
            is_active=new_entry.is_active,
            created_at=new_entry.created_at,
            updated_at=new_entry.updated_at,
            created_by_user_id=new_entry.created_by_user_id,
            pass_count=new_entry.pass_count
        )

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to add whitelist entry: {str(e)}"
        )

@router.put("/whitelist/{entry_id}", response_model=WhitelistEntryResponse)
async def update_whitelist_entry(
    entry_id: int,
    request: WhitelistEntryRequest,
    current_user: User = Depends(require_security_analyst_role),
    db: AsyncSession = Depends(get_db)
):
    """
    Update a whitelist entry
    """
    try:
        # Get existing entry
        query = select(WhitelistEntry).where(WhitelistEntry.id == entry_id)
        result = await db.execute(query)
        entry = result.scalar_one_or_none()

        if not entry:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Whitelist entry not found"
            )

        # Update entry
        entry.value = request.value
        entry.entry_type = request.entry_type
        entry.trust_level = request.trust_level
        entry.description = request.description
        entry.source = request.source
        entry.updated_at = datetime.utcnow()

        await db.commit()
        await db.refresh(entry)

        # Log audit event
        user_service = UserService(db)
        await user_service.log_audit_event(
            user_id=current_user.id,
            action=AuditAction.WHITELIST_UPDATE,
            details={
                "entry_id": entry_id,
                "value": request.value,
                "type": request.entry_type,
                "trust_level": request.trust_level
            }
        )

        return WhitelistEntryResponse(
            id=entry.id,
            value=entry.value,
            entry_type=entry.entry_type,
            trust_level=entry.trust_level,
            description=entry.description,
            source=entry.source,
            is_active=entry.is_active,
            created_at=entry.created_at,
            updated_at=entry.updated_at,
            created_by_user_id=entry.created_by_user_id,
            pass_count=entry.pass_count
        )

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update whitelist entry: {str(e)}"
        )

@router.delete("/whitelist/{entry_id}")
async def delete_whitelist_entry(
    entry_id: int,
    current_user: User = Depends(require_security_analyst_role),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a whitelist entry
    """
    try:
        # Get existing entry
        query = select(WhitelistEntry).where(WhitelistEntry.id == entry_id)
        result = await db.execute(query)
        entry = result.scalar_one_or_none()

        if not entry:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Whitelist entry not found"
            )

        # Store entry info for audit log
        entry_value = entry.value
        entry_type = entry.entry_type

        # Delete entry
        await db.delete(entry)
        await db.commit()

        # Log audit event
        user_service = UserService(db)
        await user_service.log_audit_event(
            user_id=current_user.id,
            action=AuditAction.WHITELIST_REMOVE,
            details={
                "entry_id": entry_id,
                "value": entry_value,
                "type": entry_type
            }
        )

        return {"message": f"Whitelist entry '{entry_value}' deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete whitelist entry: {str(e)}"
        )

# User Appeals Endpoints
@router.post("/appeals", response_model=dict)
async def submit_appeal(
    request: AppealRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Submit user appeal for blacklisted domain or whitelist request
    """
    user_service = UserService(db)
    
    try:
        # TODO: Implement appeal creation in database
        # For now, just log the event
        
        await user_service.log_audit_event(
            user_id=current_user.id,
            action=AuditAction.APPEAL_SUBMIT,
            details={
                "domain": request.domain,
                "appeal_type": request.appeal_type.value,
                "reason": request.reason
            }
        )
        
        return {
            "message": "Your appeal has been submitted successfully",
            "appeal_id": "temp_id",  # TODO: Return actual appeal ID
            "status": "pending",
            "estimated_review_time": "2-3 business days"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to submit appeal: {str(e)}"
        )

@router.get("/appeals/my", response_model=List[AppealResponse])
async def get_my_appeals(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get current user's appeals history
    """
    try:
        # TODO: Implement appeal retrieval from database
        # For now, return empty list
        return []
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve appeals: {str(e)}"
        )

@router.get("/stats")
async def get_security_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get security statistics and attack trends
    """
    try:
        # Get blacklist stats
        blacklist_count_query = select(func.count(ThreatEntry.id))
        blacklist_result = await db.execute(blacklist_count_query)
        blacklist_count = blacklist_result.scalar()
        
        # Get whitelist stats
        whitelist_count_query = select(func.count(WhitelistEntry.id))
        whitelist_result = await db.execute(whitelist_count_query)
        whitelist_count = whitelist_result.scalar()
        
        # Get recent attacks (mock data for now)
        return {
            "blacklist_count": blacklist_count,
            "whitelist_count": whitelist_count,
            "recent_attacks": [],  # TODO: Calculate recent attack trends
            "threat_levels": {
                "critical": 0,  # TODO: Count by threat level
                "high": 0,
                "medium": 0,
                "low": 0
            },
            "system_status": "healthy"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve security stats: {str(e)}"
        ) 