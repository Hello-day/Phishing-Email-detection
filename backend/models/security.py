"""
Security models for threat management and email analysis
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum, Text, Float, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional, Dict, Any, List

from backend.core.database import Base

class ThreatLevel(PyEnum):
    """Threat level enumeration"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class AnalysisStatus(PyEnum):
    """Analysis status enumeration"""
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRYING = "retrying"

class AppealType(PyEnum):
    """Appeal type enumeration"""
    FALSE_POSITIVE = "false_positive"  # Legitimate email marked as phishing
    FALSE_NEGATIVE = "false_negative"  # Phishing email not detected
    ANALYSIS_ERROR = "analysis_error"  # Analysis result error
    OTHER = "other"  # Other issues

class AppealStatus(PyEnum):
    """Appeal status enumeration"""
    PENDING = "pending"
    IN_REVIEW = "in_review"
    RESOLVED = "resolved"
    REJECTED = "rejected"

class ThreatEntry(Base):
    """
    Blacklist entries with threat information and AI analysis
    """
    
    __tablename__ = "threat_entries"
    
    # Primary fields
    id = Column(Integer, primary_key=True, index=True)
    domain = Column(String(255), nullable=True, index=True)
    ip_address = Column(String(45), nullable=True, index=True)  # Support IPv6
    
    # Threat classification
    threat_level = Column(Enum(ThreatLevel), default=ThreatLevel.MEDIUM, nullable=False)
    threat_category = Column(String(100), nullable=True)  # phishing, malware, spam, etc.
    
    # Statistics
    attack_count = Column(Integer, default=1, nullable=False)
    confirmed_attacks = Column(Integer, default=0, nullable=False)
    false_positive_reports = Column(Integer, default=0, nullable=False)
    
    # Detection information
    first_detected = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    last_detected = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    last_updated = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # AI Analysis
    ai_confidence = Column(Float, nullable=True)  # 0.0 to 1.0
    ai_reasoning = Column(Text, nullable=True)  # Chain-of-thought explanation
    ai_features = Column(JSON, nullable=True)  # Extracted features as JSON
    
    # Source tracking
    added_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    added_by_source = Column(String(50), default="AI_DETECTION", nullable=False)  # AI_DETECTION, MANUAL, EXTERNAL_API
    added_reason = Column(Text, nullable=True)
    
    # Validation
    is_validated = Column(Boolean, default=False, nullable=False)
    validated_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    validated_at = Column(DateTime(timezone=True), nullable=True)
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    expiry_date = Column(DateTime(timezone=True), nullable=True)
    
    # Cross-validation data
    external_validation = Column(JSON, nullable=True)  # Results from external threat APIs
    
    # Relationships
    added_by = relationship("User", foreign_keys=[added_by_user_id], backref="threat_entries_added")
    validated_by = relationship("User", foreign_keys=[validated_by_user_id], backref="threat_entries_validated")
    
    def __repr__(self) -> str:
        target = self.domain or self.ip_address
        return f"<ThreatEntry(id={self.id}, target='{target}', level='{self.threat_level.value}')>"
    
    @property
    def target(self) -> str:
        """Get the target (domain or IP address)"""
        return self.domain or self.ip_address or "Unknown"
    
    @property
    def is_expired(self) -> bool:
        """Check if the threat entry is expired"""
        if not self.expiry_date:
            return False
        return datetime.utcnow() > self.expiry_date
    
    @property
    def confidence_score(self) -> float:
        """Calculate overall confidence score"""
        base_score = self.ai_confidence or 0.5
        
        # Adjust based on attack count
        if self.attack_count > 10:
            base_score += 0.1
        elif self.attack_count > 5:
            base_score += 0.05
        
        # Adjust based on validation
        if self.is_validated:
            base_score += 0.2
        
        # Reduce for false positives
        if self.false_positive_reports > 0:
            base_score -= (self.false_positive_reports * 0.1)
        
        return min(1.0, max(0.0, base_score))
    
    def increment_attack_count(self) -> None:
        """Increment attack count and update timestamps"""
        self.attack_count += 1
        self.last_detected = datetime.utcnow()

class WhitelistEntry(Base):
    """
    Whitelist entries for trusted domains and IPs
    """
    
    __tablename__ = "whitelist_entries"
    
    # Primary fields
    id = Column(Integer, primary_key=True, index=True)
    domain = Column(String(255), nullable=True, index=True)
    ip_address = Column(String(45), nullable=True, index=True)
    
    # Entry information
    added_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    added_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    reason = Column(Text, nullable=False)
    
    # Approval workflow
    approved_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)
    approval_reason = Column(Text, nullable=True)
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    expiry_date = Column(DateTime(timezone=True), nullable=True)
    
    # Usage statistics
    usage_count = Column(Integer, default=0, nullable=False)
    last_used = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    added_by = relationship("User", foreign_keys=[added_by_user_id], backref="whitelist_entries_added")
    approved_by = relationship("User", foreign_keys=[approved_by_user_id], backref="whitelist_entries_approved")
    
    def __repr__(self) -> str:
        target = self.domain or self.ip_address
        return f"<WhitelistEntry(id={self.id}, target='{target}')>"
    
    @property
    def target(self) -> str:
        """Get the target (domain or IP address)"""
        return self.domain or self.ip_address or "Unknown"
    
    @property
    def is_expired(self) -> bool:
        """Check if the whitelist entry is expired"""
        if not self.expiry_date:
            return False
        return datetime.utcnow() > self.expiry_date
    
    @property
    def is_approved(self) -> bool:
        """Check if the entry is approved"""
        return self.approved_by_user_id is not None
    
    def record_usage(self) -> None:
        """Record usage of this whitelist entry"""
        self.usage_count += 1
        self.last_used = datetime.utcnow()

class EmailAnalysis(Base):
    """
    Email analysis results and history
    """
    
    __tablename__ = "email_analyses"
    
    # Primary fields
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Email content (hashed for privacy)
    content_hash = Column(String(64), nullable=False, index=True)  # SHA-256 hash
    email_subject = Column(String(255), nullable=True)
    sender_domain = Column(String(255), nullable=True, index=True)
    
    # Analysis results
    is_phishing = Column(Boolean, nullable=False)
    confidence_score = Column(Float, nullable=False)  # 0.0 to 1.0
    threat_level = Column(Enum(ThreatLevel), nullable=False)
    
    # AI Analysis details
    detection_model_version = Column(String(50), nullable=True)
    explanation_model_version = Column(String(50), nullable=True)
    ai_explanation = Column(Text, nullable=True)
    detected_features = Column(JSON, nullable=True)
    keywords = Column(JSON, nullable=True)  # Array of detected keywords
    
    # Processing metadata
    analysis_status = Column(Enum(AnalysisStatus), default=AnalysisStatus.PENDING, nullable=False)
    processing_time_ms = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    # User feedback
    user_feedback = Column(String(20), nullable=True)  # correct, incorrect, unsure
    feedback_comment = Column(Text, nullable=True)
    feedback_at = Column(DateTime(timezone=True), nullable=True)
    
    # Follow-up actions
    actions_taken = Column(JSON, nullable=True)  # List of actions taken
    blocked_domains = Column(JSON, nullable=True)  # Domains added to blacklist
    
    # Relationships
    user = relationship("User", backref="email_analyses")
    
    def __repr__(self) -> str:
        return f"<EmailAnalysis(id={self.id}, user_id={self.user_id}, phishing={self.is_phishing})>"
    
    @property
    def analysis_duration_seconds(self) -> Optional[float]:
        """Get analysis duration in seconds"""
        if self.processing_time_ms:
            return self.processing_time_ms / 1000.0
        return None
    
    @property
    def risk_level_text(self) -> str:
        """Get human-readable risk level"""
        if self.is_phishing:
            return f"PHISHING ({self.threat_level.value.upper()})"
        else:
            return "LEGITIMATE"
    
    def set_user_feedback(self, feedback: str, comment: Optional[str] = None) -> None:
        """Set user feedback for this analysis"""
        self.user_feedback = feedback
        self.feedback_comment = comment
        self.feedback_at = datetime.utcnow()

class UserAppeal(Base):
    """
    User appeals for email analysis results
    """

    __tablename__ = "user_appeals"

    # Primary fields
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Appeal target
    email_analysis_id = Column(Integer, ForeignKey("email_analyses.id"), nullable=True)
    domain = Column(String(255), nullable=True, index=True)
    ip_address = Column(String(45), nullable=True, index=True)
    email_content = Column(Text, nullable=True)  # Relevant email content or analysis ID

    # Appeal details
    appeal_type = Column(Enum(AppealType), nullable=False)
    description = Column(Text, nullable=False)
    priority = Column(String(20), default="medium", nullable=False)  # low, medium, high, urgent

    # Status and workflow
    status = Column(Enum(AppealStatus), default=AppealStatus.PENDING, nullable=False)
    submitted_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Admin processing
    assigned_to_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    resolved_at = Column(DateTime(timezone=True), nullable=True)

    # Admin response
    admin_response = Column(Text, nullable=True)
    admin_decision = Column(String(50), nullable=True)  # approved, rejected, needs_more_info
    resolution_notes = Column(Text, nullable=True)

    # Follow-up actions
    actions_taken = Column(JSON, nullable=True)  # List of actions taken as result
    whitelist_entry_id = Column(Integer, ForeignKey("whitelist_entries.id"), nullable=True)
    threat_entry_updated = Column(Boolean, default=False, nullable=False)

    # Metadata
    internal_notes = Column(Text, nullable=True)  # Internal admin notes
    escalated = Column(Boolean, default=False, nullable=False)
    escalation_reason = Column(Text, nullable=True)

    # Relationships
    user = relationship("User", foreign_keys=[user_id], backref="appeals_submitted")
    assigned_to = relationship("User", foreign_keys=[assigned_to_user_id], backref="appeals_assigned")
    email_analysis = relationship("EmailAnalysis", backref="appeals")
    whitelist_entry = relationship("WhitelistEntry", backref="related_appeals")

    def __repr__(self) -> str:
        return f"<UserAppeal(id={self.id}, user_id={self.user_id}, type='{self.appeal_type.value}', status='{self.status.value}')>"

    @property
    def target(self) -> str:
        """Get the appeal target (domain, IP, or analysis ID)"""
        if self.domain:
            return self.domain
        elif self.ip_address:
            return self.ip_address
        elif self.email_analysis_id:
            return f"Analysis #{self.email_analysis_id}"
        else:
            return "Unknown"

    @property
    def is_pending(self) -> bool:
        """Check if the appeal is still pending"""
        return self.status == AppealStatus.PENDING

    @property
    def is_resolved(self) -> bool:
        """Check if the appeal is resolved"""
        return self.status == AppealStatus.RESOLVED

    @property
    def processing_time_hours(self) -> Optional[float]:
        """Get processing time in hours"""
        if not self.resolved_at:
            return None

        duration = self.resolved_at - self.submitted_at
        return duration.total_seconds() / 3600.0

    @property
    def age_hours(self) -> float:
        """Get appeal age in hours"""
        duration = datetime.utcnow() - self.submitted_at
        return duration.total_seconds() / 3600.0

    def assign_to_admin(self, admin_user_id: int) -> None:
        """Assign this appeal to an admin for review"""
        self.assigned_to_user_id = admin_user_id
        self.status = AppealStatus.IN_REVIEW
        self.reviewed_at = datetime.utcnow()

    def resolve(self, admin_response: str, decision: str, admin_user_id: int, actions_taken: Optional[List[str]] = None) -> None:
        """Resolve this appeal with admin decision"""
        self.status = AppealStatus.RESOLVED
        self.admin_response = admin_response
        self.admin_decision = decision
        self.resolved_at = datetime.utcnow()
        self.assigned_to_user_id = admin_user_id

        if actions_taken:
            self.actions_taken = actions_taken

    def reject(self, admin_response: str, admin_user_id: int) -> None:
        """Reject this appeal with reason"""
        self.status = AppealStatus.REJECTED
        self.admin_response = admin_response
        self.admin_decision = "rejected"
        self.resolved_at = datetime.utcnow()
        self.assigned_to_user_id = admin_user_id

# Index definitions for better query performance
from sqlalchemy import Index

# Threat entry indexes
Index('idx_threat_domain_active', ThreatEntry.domain, ThreatEntry.is_active)
Index('idx_threat_ip_active', ThreatEntry.ip_address, ThreatEntry.is_active)
Index('idx_threat_level_detected', ThreatEntry.threat_level, ThreatEntry.last_detected)
Index('idx_threat_source_added', ThreatEntry.added_by_source, ThreatEntry.first_detected)

# Whitelist entry indexes
Index('idx_whitelist_domain_active', WhitelistEntry.domain, WhitelistEntry.is_active)
Index('idx_whitelist_ip_active', WhitelistEntry.ip_address, WhitelistEntry.is_active)
Index('idx_whitelist_added_approved', WhitelistEntry.added_at, WhitelistEntry.approved_at)

# Email analysis indexes
Index('idx_analysis_user_created', EmailAnalysis.user_id, EmailAnalysis.created_at)
Index('idx_analysis_hash_created', EmailAnalysis.content_hash, EmailAnalysis.created_at)
Index('idx_analysis_phishing_confidence', EmailAnalysis.is_phishing, EmailAnalysis.confidence_score)
Index('idx_analysis_sender_domain', EmailAnalysis.sender_domain, EmailAnalysis.created_at) 