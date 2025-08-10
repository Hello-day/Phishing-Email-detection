"""
Security Service Layer
Handles blacklist/whitelist management, user appeals, and security decision logic
"""

from typing import List, Optional, Dict, Any, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, desc
from sqlalchemy.orm import selectinload
from datetime import datetime, timedelta
import logging

from backend.models.security import ThreatEntry, WhitelistEntry, EmailAnalysis, ThreatLevel, AnalysisStatus
from backend.models.user import User, UserRole
from backend.models.audit import AuditLog, AuditAction
from backend.services.user_service import UserService

logger = logging.getLogger(__name__)

class SecurityService:
    """
    Service layer for security-related operations
    """
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_service = UserService(db)
    
    # Blacklist Management
    async def get_blacklist_entries(
        self,
        page: int = 1,
        page_size: int = 20,
        search: Optional[str] = None,
        threat_level: Optional[ThreatLevel] = None,
        sort_by: str = "last_updated",
        sort_order: str = "desc"
    ) -> Tuple[List[ThreatEntry], int]:
        """Get paginated blacklist entries with search and filtering"""
        
        query = select(ThreatEntry)
        
        # Apply search filter
        if search:
            search_filter = or_(
                ThreatEntry.domain.ilike(f"%{search}%"),
                ThreatEntry.ip_address.ilike(f"%{search}%") if search else False
            )
            query = query.where(search_filter)
        
        # Apply threat level filter
        if threat_level:
            query = query.where(ThreatEntry.threat_level == threat_level)
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        result = await self.db.execute(count_query)
        total_count = result.scalar()
        
        # Apply sorting
        if hasattr(ThreatEntry, sort_by):
            order_field = getattr(ThreatEntry, sort_by)
            if sort_order.lower() == "desc":
                query = query.order_by(desc(order_field))
            else:
                query = query.order_by(order_field)
        
        # Apply pagination
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)
        
        result = await self.db.execute(query)
        entries = result.scalars().all()
        
        return list(entries), total_count
    
    async def add_blacklist_entry(
        self,
        domain: Optional[str] = None,
        ip_address: Optional[str] = None,
        threat_level: ThreatLevel = ThreatLevel.MEDIUM,
        reason: str = "",
        source: str = "MANUAL",
        ai_analysis: Optional[Dict[str, Any]] = None,
        added_by_user_id: int = None
    ) -> ThreatEntry:
        """Add new entry to blacklist"""
        
        if not domain and not ip_address:
            raise ValueError("Either domain or IP address must be provided")
        
        # Check if entry already exists
        existing_query = select(ThreatEntry).where(
            or_(
                ThreatEntry.domain == domain if domain else False,
                ThreatEntry.ip_address == ip_address if ip_address else False
            )
        )
        result = await self.db.execute(existing_query)
        existing_entry = result.scalar_one_or_none()
        
        if existing_entry:
            # Update existing entry
            existing_entry.threat_level = threat_level
            existing_entry.last_updated = datetime.utcnow()
            existing_entry.attack_count += 1
            existing_entry.detection_source = source
            if ai_analysis:
                existing_entry.ai_analysis_summary = ai_analysis.get("summary", "")
                existing_entry.ai_confidence = ai_analysis.get("confidence", 0.0)
            
            await self.db.commit()
            
            # Log audit event
            if added_by_user_id:
                await self.user_service.log_audit_event(
                    user_id=added_by_user_id,
                    action=AuditAction.UPDATE_BLACKLIST,
                    details={
                        "entry_id": existing_entry.id,
                        "domain": domain,
                        "ip_address": ip_address,
                        "threat_level": threat_level.value,
                        "reason": reason,
                        "action": "updated_existing"
                    }
                )
            
            return existing_entry
        
        # Create new entry
        threat_entry = ThreatEntry(
            domain=domain,
            ip_address=ip_address,
            threat_level=threat_level,
            attack_count=1,
            first_detected=datetime.utcnow(),
            last_updated=datetime.utcnow(),
            detection_source=source,
            ai_analysis_summary=ai_analysis.get("summary", "") if ai_analysis else "",
            ai_confidence=ai_analysis.get("confidence", 0.0) if ai_analysis else 0.0,
            cross_validation_status=ai_analysis.get("cross_validation", "PENDING") if ai_analysis else "PENDING",
            added_by_source="ADMIN_MANUAL" if source == "MANUAL" else "AI_SYSTEM",
            added_reason=reason
        )
        
        self.db.add(threat_entry)
        await self.db.commit()
        await self.db.refresh(threat_entry)
        
        # Log audit event
        if added_by_user_id:
            await self.user_service.log_audit_event(
                user_id=added_by_user_id,
                action=AuditAction.CREATE_BLACKLIST,
                details={
                    "entry_id": threat_entry.id,
                    "domain": domain,
                    "ip_address": ip_address,
                    "threat_level": threat_level.value,
                    "reason": reason,
                    "source": source
                }
            )
        
        return threat_entry
    
    async def remove_blacklist_entry(
        self,
        entry_id: int,
        reason: str,
        removed_by_user_id: int
    ) -> bool:
        """Remove entry from blacklist"""
        
        # Get entry
        query = select(ThreatEntry).where(ThreatEntry.id == entry_id)
        result = await self.db.execute(query)
        entry = result.scalar_one_or_none()
        
        if not entry:
            return False
        
        # Store details for audit
        entry_details = {
            "entry_id": entry_id,
            "domain": entry.domain,
            "ip_address": entry.ip_address,
            "threat_level": entry.threat_level.value,
            "attack_count": entry.attack_count,
            "reason": reason
        }
        
        # Remove entry
        await self.db.delete(entry)
        await self.db.commit()
        
        # Log audit event
        await self.user_service.log_audit_event(
            user_id=removed_by_user_id,
            action=AuditAction.DELETE_BLACKLIST,
            details=entry_details
        )
        
        return True
    
    # Whitelist Management
    async def get_whitelist_entries(
        self,
        page: int = 1,
        page_size: int = 20,
        search: Optional[str] = None,
        added_by_source: Optional[str] = None
    ) -> Tuple[List[WhitelistEntry], int]:
        """Get paginated whitelist entries"""
        
        query = select(WhitelistEntry).options(selectinload(WhitelistEntry.added_by_user))
        
        # Apply search filter
        if search:
            search_filter = or_(
                WhitelistEntry.domain.ilike(f"%{search}%"),
                WhitelistEntry.ip_address.ilike(f"%{search}%") if search else False
            )
            query = query.where(search_filter)
        
        # Apply source filter
        if added_by_source:
            query = query.where(WhitelistEntry.added_by_source == added_by_source)
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        result = await self.db.execute(count_query)
        total_count = result.scalar()
        
        # Apply sorting and pagination
        query = query.order_by(desc(WhitelistEntry.added_date))
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)
        
        result = await self.db.execute(query)
        entries = result.scalars().all()
        
        return list(entries), total_count
    
    async def add_whitelist_entry(
        self,
        domain: Optional[str] = None,
        ip_address: Optional[str] = None,
        reason: str = "",
        added_by_user_id: int = None,
        added_by_source: str = "MANUAL",
        appeal_id: Optional[int] = None
    ) -> WhitelistEntry:
        """Add new entry to whitelist"""
        
        if not domain and not ip_address:
            raise ValueError("Either domain or IP address must be provided")
        
        # Check if entry already exists
        existing_query = select(WhitelistEntry).where(
            or_(
                WhitelistEntry.domain == domain if domain else False,
                WhitelistEntry.ip_address == ip_address if ip_address else False
            )
        )
        result = await self.db.execute(existing_query)
        existing_entry = result.scalar_one_or_none()
        
        if existing_entry:
            # Update existing entry
            existing_entry.last_used = datetime.utcnow()
            existing_entry.use_count += 1
            await self.db.commit()
            return existing_entry
        
        # Create new entry
        whitelist_entry = WhitelistEntry(
            domain=domain,
            ip_address=ip_address,
            added_by_user_id=added_by_user_id,
            added_by_source=added_by_source,
            added_date=datetime.utcnow(),
            reason=reason,
            is_active=True,
            use_count=0,
            related_appeal_id=appeal_id
        )
        
        self.db.add(whitelist_entry)
        await self.db.commit()
        await self.db.refresh(whitelist_entry)
        
        # Log audit event
        if added_by_user_id:
            await self.user_service.log_audit_event(
                user_id=added_by_user_id,
                action=AuditAction.CREATE_WHITELIST,
                details={
                    "entry_id": whitelist_entry.id,
                    "domain": domain,
                    "ip_address": ip_address,
                    "reason": reason,
                    "source": added_by_source,
                    "appeal_id": appeal_id
                }
            )
        
        return whitelist_entry
    
    async def remove_whitelist_entry(
        self,
        entry_id: int,
        reason: str,
        removed_by_user_id: int
    ) -> bool:
        """Remove entry from whitelist"""
        
        query = select(WhitelistEntry).where(WhitelistEntry.id == entry_id)
        result = await self.db.execute(query)
        entry = result.scalar_one_or_none()
        
        if not entry:
            return False
        
        # Store details for audit
        entry_details = {
            "entry_id": entry_id,
            "domain": entry.domain,
            "ip_address": entry.ip_address,
            "added_by_source": entry.added_by_source,
            "reason": reason
        }
        
        # Remove entry
        await self.db.delete(entry)
        await self.db.commit()
        
        # Log audit event
        await self.user_service.log_audit_event(
            user_id=removed_by_user_id,
            action=AuditAction.DELETE_WHITELIST,
            details=entry_details
        )
        
        return True
    
    # Security Checks
    async def check_domain_status(self, domain: str) -> Dict[str, Any]:
        """Check if domain is in blacklist or whitelist"""
        
        # Check blacklist
        blacklist_query = select(ThreatEntry).where(ThreatEntry.domain == domain)
        blacklist_result = await self.db.execute(blacklist_query)
        blacklist_entry = blacklist_result.scalar_one_or_none()
        
        # Check whitelist
        whitelist_query = select(WhitelistEntry).where(
            and_(WhitelistEntry.domain == domain, WhitelistEntry.is_active == True)
        )
        whitelist_result = await self.db.execute(whitelist_query)
        whitelist_entry = whitelist_result.scalar_one_or_none()
        
        return {
            "domain": domain,
            "is_blacklisted": blacklist_entry is not None,
            "is_whitelisted": whitelist_entry is not None,
            "blacklist_entry": blacklist_entry,
            "whitelist_entry": whitelist_entry,
            "recommendation": self._get_domain_recommendation(blacklist_entry, whitelist_entry)
        }
    
    def _get_domain_recommendation(
        self,
        blacklist_entry: Optional[ThreatEntry],
        whitelist_entry: Optional[WhitelistEntry]
    ) -> str:
        """Get security recommendation for domain"""
        
        if whitelist_entry:
            return "ALLOW - Domain is whitelisted and trusted"
        
        if blacklist_entry:
            if blacklist_entry.threat_level == ThreatLevel.CRITICAL:
                return "BLOCK IMMEDIATELY - Critical threat detected"
            elif blacklist_entry.threat_level == ThreatLevel.HIGH:
                return "BLOCK - High-risk domain with multiple attack patterns"
            elif blacklist_entry.threat_level == ThreatLevel.MEDIUM:
                return "CAUTION - Potentially suspicious domain"
            else:
                return "MONITOR - Low-level threat indicators detected"
        
        return "ANALYZE - Domain not in security lists, requires AI analysis"
    
    # Analytics and Statistics
    async def get_security_statistics(self, days: int = 30) -> Dict[str, Any]:
        """Get security statistics for dashboard"""
        
        since_date = datetime.utcnow() - timedelta(days=days)
        
        # Blacklist statistics
        blacklist_count_query = select(func.count()).select_from(ThreatEntry)
        blacklist_count_result = await self.db.execute(blacklist_count_query)
        total_blacklist = blacklist_count_result.scalar()
        
        # Recent threats
        recent_threats_query = select(func.count()).select_from(ThreatEntry).where(
            ThreatEntry.first_detected >= since_date
        )
        recent_threats_result = await self.db.execute(recent_threats_query)
        recent_threats = recent_threats_result.scalar()
        
        # Whitelist statistics
        whitelist_count_query = select(func.count()).select_from(WhitelistEntry).where(
            WhitelistEntry.is_active == True
        )
        whitelist_count_result = await self.db.execute(whitelist_count_query)
        total_whitelist = whitelist_count_result.scalar()
        
        # Threat level distribution
        threat_distribution_query = select(
            ThreatEntry.threat_level,
            func.count().label('count')
        ).group_by(ThreatEntry.threat_level)
        threat_distribution_result = await self.db.execute(threat_distribution_query)
        threat_distribution = {row.threat_level.value: row.count for row in threat_distribution_result}
        
        # Recent analysis statistics
        recent_analysis_query = select(func.count()).select_from(EmailAnalysis).where(
            EmailAnalysis.analyzed_at >= since_date
        )
        recent_analysis_result = await self.db.execute(recent_analysis_query)
        recent_analyses = recent_analysis_result.scalar()
        
        return {
            "total_blacklist_entries": total_blacklist,
            "total_whitelist_entries": total_whitelist,
            "recent_threats_detected": recent_threats,
            "recent_analyses_performed": recent_analyses,
            "threat_level_distribution": threat_distribution,
            "period_days": days,
            "generated_at": datetime.utcnow().isoformat()
        } 