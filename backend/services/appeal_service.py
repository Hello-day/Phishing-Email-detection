"""
Appeal Service Layer
Handles user appeal submissions and administrative appeal processing
"""

from typing import List, Optional, Dict, Any, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, desc
from sqlalchemy.orm import selectinload
from datetime import datetime, timedelta
from enum import Enum
import logging

from backend.models.security import ThreatEntry, WhitelistEntry
from backend.models.user import User, UserRole
from backend.models.audit import AuditLog, AuditAction
from backend.services.user_service import UserService
from backend.services.security_service import SecurityService

logger = logging.getLogger(__name__)

class AppealType(Enum):
    """Appeal type enumeration"""
    POST_ACTION = "post_action"      # User already added domain, requesting confirmation
    REVIEW_REQUEST = "review_request" # Requesting security review and whitelist addition

class AppealStatus(Enum):
    """Appeal status enumeration"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    ESCALATED = "escalated"

# Create Appeal model if not exists (should be added to models/security.py)
class UserAppeal:
    """
    Temporary Appeal model definition - should be moved to models/security.py
    """
    def __init__(self):
        # This should be a proper SQLAlchemy model
        self.id = None
        self.user_id = None
        self.domain = None
        self.ip_address = None
        self.appeal_type = None
        self.reason = None
        self.status = AppealStatus.PENDING
        self.submitted_at = datetime.utcnow()
        self.processed_at = None
        self.processed_by_user_id = None
        self.admin_decision = None
        self.admin_reason = None
        self.original_threat_data = None

class AppealService:
    """
    Service layer for user appeals and administrative processing
    """
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_service = UserService(db)
        self.security_service = SecurityService(db)
    
    # User Appeal Submission
    async def submit_appeal(
        self,
        user_id: int,
        domain: Optional[str] = None,
        ip_address: Optional[str] = None,
        appeal_type: AppealType = AppealType.REVIEW_REQUEST,
        reason: str = "",
        evidence_files: Optional[List[str]] = None,
        misclassification_types: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Submit a new user appeal"""
        
        if not domain and not ip_address:
            raise ValueError("Either domain or IP address must be provided")
        
        if not reason or len(reason.strip()) < 10:
            raise ValueError("Appeal reason must be at least 10 characters long")
        
        # Check if user already has pending appeal for this domain/IP
        existing_appeal = await self._check_existing_appeal(user_id, domain, ip_address)
        if existing_appeal:
            return {
                "success": False,
                "error": "You already have a pending appeal for this domain/IP",
                "existing_appeal_id": existing_appeal.id
            }
        
        # Get original threat data if exists
        original_threat_data = None
        if domain:
            domain_status = await self.security_service.check_domain_status(domain)
            if domain_status["is_blacklisted"]:
                original_threat_data = {
                    "threat_entry": domain_status["blacklist_entry"],
                    "threat_level": domain_status["blacklist_entry"].threat_level.value,
                    "attack_count": domain_status["blacklist_entry"].attack_count,
                    "ai_analysis": domain_status["blacklist_entry"].ai_analysis_summary
                }
        
        # Create appeal record (Note: This would need actual UserAppeal model)
        appeal_data = {
            "user_id": user_id,
            "domain": domain,
            "ip_address": ip_address,
            "appeal_type": appeal_type.value,
            "reason": reason.strip(),
            "status": AppealStatus.PENDING.value,
            "submitted_at": datetime.utcnow(),
            "evidence_files": evidence_files or [],
            "misclassification_types": misclassification_types or [],
            "original_threat_data": original_threat_data
        }
        
        # TODO: Replace with actual database insert when UserAppeal model is implemented
        appeal_id = await self._create_appeal_record(appeal_data)
        
        # Log audit event
        await self.user_service.log_audit_event(
            user_id=user_id,
            action=AuditAction.SUBMIT_APPEAL,
            details={
                "appeal_id": appeal_id,
                "domain": domain,
                "ip_address": ip_address,
                "appeal_type": appeal_type.value,
                "reason_length": len(reason),
                "has_evidence": bool(evidence_files)
            }
        )
        
        # Send notification to administrators
        await self._notify_administrators_new_appeal(appeal_id, appeal_data)
        
        return {
            "success": True,
            "appeal_id": appeal_id,
            "status": AppealStatus.PENDING.value,
            "estimated_processing_time": "2-3 business days",
            "reference_number": f"APP-{appeal_id}-{datetime.utcnow().strftime('%Y%m')}"
        }
    
    async def get_user_appeals(
        self,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
        status_filter: Optional[AppealStatus] = None
    ) -> Tuple[List[Dict[str, Any]], int]:
        """Get user's appeal history"""
        
        # TODO: Replace with actual database query when UserAppeal model is implemented
        appeals_data = await self._get_user_appeals_from_db(
            user_id, page, page_size, status_filter
        )
        
        appeals = []
        for appeal_data in appeals_data["appeals"]:
            appeals.append({
                "id": appeal_data["id"],
                "domain": appeal_data["domain"],
                "ip_address": appeal_data["ip_address"],
                "appeal_type": appeal_data["appeal_type"],
                "status": appeal_data["status"],
                "submitted_at": appeal_data["submitted_at"],
                "processed_at": appeal_data.get("processed_at"),
                "admin_decision": appeal_data.get("admin_decision"),
                "reference_number": f"APP-{appeal_data['id']}-{appeal_data['submitted_at'].strftime('%Y%m')}"
            })
        
        return appeals, appeals_data["total_count"]
    
    # Administrative Appeal Processing
    async def get_pending_appeals(
        self,
        page: int = 1,
        page_size: int = 20,
        appeal_type_filter: Optional[AppealType] = None,
        priority_sort: bool = True
    ) -> Tuple[List[Dict[str, Any]], int]:
        """Get pending appeals for administrative review"""
        
        # TODO: Replace with actual database query
        appeals_data = await self._get_pending_appeals_from_db(
            page, page_size, appeal_type_filter, priority_sort
        )
        
        appeals = []
        for appeal_data in appeals_data["appeals"]:
            # Enrich appeal data with additional context
            appeal_context = await self._build_appeal_decision_context(appeal_data)
            
            appeals.append({
                "id": appeal_data["id"],
                "user_info": appeal_context["user_info"],
                "domain": appeal_data["domain"],
                "ip_address": appeal_data["ip_address"],
                "appeal_type": appeal_data["appeal_type"],
                "reason": appeal_data["reason"],
                "submitted_at": appeal_data["submitted_at"],
                "priority_score": appeal_context["priority_score"],
                "risk_assessment": appeal_context["risk_assessment"],
                "original_analysis": appeal_context["original_analysis"],
                "user_history": appeal_context["user_appeal_history"],
                "similar_appeals": appeal_context["similar_appeals"]
            })
        
        return appeals, appeals_data["total_count"]
    
    async def process_appeal(
        self,
        appeal_id: int,
        admin_user_id: int,
        decision: str,  # "approve" or "reject"
        admin_reason: str,
        create_whitelist_entry: bool = False
    ) -> Dict[str, Any]:
        """Process an appeal with administrative decision"""
        
        if decision not in ["approve", "reject"]:
            raise ValueError("Decision must be 'approve' or 'reject'")
        
        if not admin_reason or len(admin_reason.strip()) < 5:
            raise ValueError("Admin reason must be provided")
        
        # Get appeal details
        appeal_data = await self._get_appeal_by_id(appeal_id)
        if not appeal_data:
            raise ValueError(f"Appeal {appeal_id} not found")
        
        if appeal_data["status"] != AppealStatus.PENDING.value:
            raise ValueError(f"Appeal {appeal_id} is already processed")
        
        # Verify admin permissions
        admin_user = await self.user_service.get_user_by_id(admin_user_id)
        if not admin_user or admin_user.role not in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
            raise ValueError("Insufficient permissions to process appeals")
        
        # Process the decision
        processed_at = datetime.utcnow()
        status = AppealStatus.APPROVED if decision == "approve" else AppealStatus.REJECTED
        
        # Update appeal record
        await self._update_appeal_status(
            appeal_id, status, admin_user_id, admin_reason, processed_at
        )
        
        # Handle approval actions
        whitelist_entry_id = None
        if decision == "approve":
            if create_whitelist_entry and appeal_data["domain"]:
                # Add to whitelist
                whitelist_entry = await self.security_service.add_whitelist_entry(
                    domain=appeal_data["domain"],
                    ip_address=appeal_data["ip_address"],
                    reason=f"Approved via appeal {appeal_id}: {admin_reason}",
                    added_by_user_id=admin_user_id,
                    added_by_source="APPEAL_APPROVED",
                    appeal_id=appeal_id
                )
                whitelist_entry_id = whitelist_entry.id
            
            # Remove from blacklist if exists
            if appeal_data["domain"]:
                domain_status = await self.security_service.check_domain_status(appeal_data["domain"])
                if domain_status["is_blacklisted"]:
                    await self.security_service.remove_blacklist_entry(
                        domain_status["blacklist_entry"].id,
                        f"Removed via approved appeal {appeal_id}",
                        admin_user_id
                    )
        
        # Log audit event
        await self.user_service.log_audit_event(
            user_id=admin_user_id,
            action=AuditAction.PROCESS_APPEAL,
            details={
                "appeal_id": appeal_id,
                "user_id": appeal_data["user_id"],
                "decision": decision,
                "admin_reason": admin_reason,
                "domain": appeal_data["domain"],
                "ip_address": appeal_data["ip_address"],
                "whitelist_entry_created": whitelist_entry_id is not None,
                "whitelist_entry_id": whitelist_entry_id
            }
        )
        
        # Notify user of decision
        await self._notify_user_appeal_decision(appeal_data, decision, admin_reason)
        
        return {
            "success": True,
            "appeal_id": appeal_id,
            "decision": decision,
            "processed_at": processed_at.isoformat(),
            "whitelist_entry_id": whitelist_entry_id,
            "admin_user": admin_user.username
        }
    
    # Helper Methods (These would need proper implementation with actual database models)
    async def _check_existing_appeal(
        self, user_id: int, domain: Optional[str], ip_address: Optional[str]
    ):
        """Check if user has existing pending appeal"""
        # TODO: Implement with actual UserAppeal model
        return None
    
    async def _create_appeal_record(self, appeal_data: Dict[str, Any]) -> int:
        """Create appeal record in database"""
        # TODO: Implement with actual UserAppeal model
        # This is a placeholder that would create the actual database record
        return 12345  # Mock appeal ID
    
    async def _get_user_appeals_from_db(
        self, user_id: int, page: int, page_size: int, status_filter: Optional[AppealStatus]
    ) -> Dict[str, Any]:
        """Get user appeals from database"""
        # TODO: Implement with actual UserAppeal model
        return {
            "appeals": [],
            "total_count": 0
        }
    
    async def _get_pending_appeals_from_db(
        self, page: int, page_size: int, appeal_type_filter: Optional[AppealType], priority_sort: bool
    ) -> Dict[str, Any]:
        """Get pending appeals from database"""
        # TODO: Implement with actual UserAppeal model
        return {
            "appeals": [],
            "total_count": 0
        }
    
    async def _get_appeal_by_id(self, appeal_id: int) -> Optional[Dict[str, Any]]:
        """Get appeal by ID"""
        # TODO: Implement with actual UserAppeal model
        return None
    
    async def _update_appeal_status(
        self, appeal_id: int, status: AppealStatus, admin_user_id: int, 
        admin_reason: str, processed_at: datetime
    ):
        """Update appeal status in database"""
        # TODO: Implement with actual UserAppeal model
        pass
    
    async def _build_appeal_decision_context(self, appeal_data: Dict[str, Any]) -> Dict[str, Any]:
        """Build comprehensive context for appeal decision"""
        
        # Get user information
        user = await self.user_service.get_user_by_id(appeal_data["user_id"])
        user_info = {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": user.role.value,
            "registration_date": user.created_at,
            "last_login": user.last_login
        } if user else None
        
        # Calculate priority score based on various factors
        priority_score = self._calculate_appeal_priority(appeal_data, user)
        
        # Get risk assessment
        risk_assessment = await self._assess_appeal_risk(appeal_data)
        
        # Get user's appeal history
        user_appeal_history = await self._get_user_appeal_statistics(appeal_data["user_id"])
        
        # Find similar appeals
        similar_appeals = await self._find_similar_appeals(appeal_data)
        
        return {
            "user_info": user_info,
            "priority_score": priority_score,
            "risk_assessment": risk_assessment,
            "original_analysis": appeal_data.get("original_threat_data"),
            "user_appeal_history": user_appeal_history,
            "similar_appeals": similar_appeals
        }
    
    def _calculate_appeal_priority(self, appeal_data: Dict[str, Any], user: Optional[User]) -> int:
        """Calculate appeal priority score (1-10, 10 being highest priority)"""
        
        score = 5  # Base priority
        
        # User role considerations
        if user:
            if user.role in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
                score += 2
            elif user.role == UserRole.MODERATOR:
                score += 1
        
        # Appeal type considerations
        if appeal_data["appeal_type"] == AppealType.POST_ACTION.value:
            score += 1  # Post-action appeals are slightly higher priority
        
        # Urgency indicators in reason text
        urgent_keywords = ["urgent", "business critical", "production", "emergency"]
        reason_lower = appeal_data["reason"].lower()
        if any(keyword in reason_lower for keyword in urgent_keywords):
            score += 1
        
        # Length and quality of reason
        if len(appeal_data["reason"]) > 200:  # Detailed reasoning
            score += 1
        
        # Time-based priority (older appeals get higher priority)
        days_pending = (datetime.utcnow() - appeal_data["submitted_at"]).days
        if days_pending > 7:
            score += 2
        elif days_pending > 3:
            score += 1
        
        return min(max(score, 1), 10)  # Clamp between 1-10
    
    async def _assess_appeal_risk(self, appeal_data: Dict[str, Any]) -> Dict[str, Any]:
        """Assess risk of approving the appeal"""
        
        risk_factors = []
        risk_score = 0  # 0-100, higher is riskier
        
        # Check original threat level
        if appeal_data.get("original_threat_data"):
            threat_data = appeal_data["original_threat_data"]
            threat_level = threat_data.get("threat_level", "").lower()
            
            if threat_level == "critical":
                risk_score += 40
                risk_factors.append("Original classification was CRITICAL")
            elif threat_level == "high":
                risk_score += 25
                risk_factors.append("Original classification was HIGH")
            elif threat_level == "medium":
                risk_score += 10
                risk_factors.append("Original classification was MEDIUM")
            
            # High attack count indicates persistent threat
            attack_count = threat_data.get("attack_count", 0)
            if attack_count > 10:
                risk_score += 20
                risk_factors.append(f"High attack count: {attack_count}")
            elif attack_count > 5:
                risk_score += 10
                risk_factors.append(f"Moderate attack count: {attack_count}")
        
        # Domain/IP reputation check (mock implementation)
        if appeal_data.get("domain"):
            domain = appeal_data["domain"]
            if any(suspicious in domain.lower() for suspicious in ["temp", "temp-", "tmp", "test"]):
                risk_score += 15
                risk_factors.append("Domain contains temporary/test indicators")
        
        # Determine risk level
        if risk_score >= 60:
            risk_level = "HIGH"
        elif risk_score >= 30:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"
        
        return {
            "risk_score": risk_score,
            "risk_level": risk_level,
            "risk_factors": risk_factors,
            "recommendation": self._get_risk_recommendation(risk_level, risk_score)
        }
    
    def _get_risk_recommendation(self, risk_level: str, risk_score: int) -> str:
        """Get recommendation based on risk assessment"""
        
        if risk_level == "HIGH":
            return "CAUTION: High-risk appeal. Requires senior admin review and additional verification."
        elif risk_level == "MEDIUM":
            return "REVIEW: Moderate risk. Verify user business justification and consider temporary approval."
        else:
            return "STANDARD: Low risk. Standard approval process applies."
    
    async def _get_user_appeal_statistics(self, user_id: int) -> Dict[str, Any]:
        """Get user's appeal history statistics"""
        # TODO: Implement with actual UserAppeal model
        return {
            "total_appeals": 0,
            "approved_appeals": 0,
            "rejected_appeals": 0,
            "approval_rate": 0.0,
            "last_appeal_date": None,
            "average_processing_time": "N/A"
        }
    
    async def _find_similar_appeals(self, appeal_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Find similar appeals for context"""
        # TODO: Implement similarity search with actual UserAppeal model
        return []
    
    async def _notify_administrators_new_appeal(self, appeal_id: int, appeal_data: Dict[str, Any]):
        """Notify administrators of new appeal"""
        # TODO: Implement notification system (email, in-app notifications, etc.)
        logger.info(f"New appeal {appeal_id} submitted for domain {appeal_data['domain']}")
    
    async def _notify_user_appeal_decision(
        self, appeal_data: Dict[str, Any], decision: str, admin_reason: str
    ):
        """Notify user of appeal decision"""
        # TODO: Implement user notification system
        logger.info(f"Appeal {appeal_data['id']} {decision} for user {appeal_data['user_id']}") 