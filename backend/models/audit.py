"""
Audit models for security logging and accountability
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional, Dict, Any

from backend.core.database import Base

class AuditAction(PyEnum):
    """Audit action enumeration"""
    # Authentication actions
    LOGIN = "login"
    LOGOUT = "logout"
    FAILED_LOGIN = "failed_login"
    PASSWORD_CHANGE = "password_change"
    PASSWORD_RESET = "password_reset"
    
    # User management actions
    USER_CREATE = "user_create"
    USER_UPDATE = "user_update"
    USER_DELETE = "user_delete"
    USER_ACTIVATE = "user_activate"
    USER_DEACTIVATE = "user_deactivate"
    USER_ROLE_CHANGE = "user_role_change"
    
    # Security actions
    EMAIL_ANALYSIS = "email_analysis"
    THREAT_DETECTED = "threat_detected"
    THREAT_ADD = "threat_add"
    THREAT_REMOVE = "threat_remove"
    THREAT_UPDATE = "threat_update"
    BLACKLIST_ADD = "blacklist_add"
    BLACKLIST_REMOVE = "blacklist_remove"
    WHITELIST_ADD = "whitelist_add"
    WHITELIST_REMOVE = "whitelist_remove"
    WHITELIST_UPDATE = "whitelist_update"

    # Profile actions
    PROFILE_UPDATE = "profile_update"
    
    # Appeal actions
    APPEAL_SUBMIT = "appeal_submit"
    APPEAL_ASSIGN = "appeal_assign"
    APPEAL_RESOLVE = "appeal_resolve"
    APPEAL_REJECT = "appeal_reject"
    APPEAL_CANCEL = "appeal_cancel"
    APPEAL_REVIEW = "appeal_review"
    
    # AI model actions
    MODEL_CONFIG_UPDATE = "model_config_update"
    MODEL_RESTART = "model_restart"
    MODEL_UPDATE = "model_update"
    MODEL_DIAGNOSTICS = "model_diagnostics"
    MODEL_RETRAIN = "model_retrain"
    MODEL_DEPLOY = "model_deploy"
    
    # System actions
    SYSTEM_CONFIG_CHANGE = "system_config_change"
    DATA_EXPORT = "data_export"
    DATA_IMPORT = "data_import"
    BULK_OPERATION = "bulk_operation"
    
    # Security incidents
    SECURITY_ALERT = "security_alert"
    SUSPICIOUS_ACTIVITY = "suspicious_activity"
    ACCESS_DENIED = "access_denied"
    
    # Data access
    VIEW_SENSITIVE_DATA = "view_sensitive_data"
    DOWNLOAD_DATA = "download_data"
    SEARCH_DATA = "search_data"

class AuditLog(Base):
    """
    Comprehensive audit log for all system actions
    """
    
    __tablename__ = "audit_logs"
    
    # Primary fields
    id = Column(Integer, primary_key=True, index=True)
    
    # Action details
    action = Column(Enum(AuditAction), nullable=False, index=True)
    resource_type = Column(String(50), nullable=False)  # user, threat_entry, whitelist_entry, etc.
    resource_id = Column(String(100), nullable=True)  # ID of the affected resource
    
    # User information
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # Null for system actions
    user_email = Column(String(255), nullable=True)  # Stored for historical reference
    user_role = Column(String(50), nullable=True)
    
    # Session and request details
    session_id = Column(String(255), nullable=True)
    ip_address = Column(String(45), nullable=True)  # Support IPv6
    user_agent = Column(Text, nullable=True)
    
    # Action context
    description = Column(Text, nullable=False)
    result = Column(String(20), nullable=False)  # SUCCESS, FAILURE, PARTIAL
    error_message = Column(Text, nullable=True)
    
    # Additional data
    old_values = Column(JSON, nullable=True)  # Previous state (for updates)
    new_values = Column(JSON, nullable=True)  # New state (for updates)
    context_data = Column(JSON, nullable=True)  # Additional context data
    
    # Timing information
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)
    duration_ms = Column(Integer, nullable=True)  # Action duration in milliseconds
    
    # Security classification
    severity = Column(String(20), default="INFO", nullable=False)  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    is_security_relevant = Column(Boolean, default=False, nullable=False)
    requires_investigation = Column(Boolean, default=False, nullable=False)
    
    # Data retention
    retention_category = Column(String(50), default="STANDARD", nullable=False)  # STANDARD, EXTENDED, PERMANENT
    
    # Relationships
    user = relationship("User", backref="audit_logs")
    
    def __repr__(self) -> str:
        return f"<AuditLog(id={self.id}, action='{self.action.value}', user_id={self.user_id})>"
    
    @property
    def action_duration_seconds(self) -> Optional[float]:
        """Get action duration in seconds"""
        if self.duration_ms:
            return self.duration_ms / 1000.0
        return None
    
    @property
    def is_successful(self) -> bool:
        """Check if the action was successful"""
        return self.result == "SUCCESS"
    
    @property
    def is_failed(self) -> bool:
        """Check if the action failed"""
        return self.result == "FAILURE"
    
    @property
    def risk_score(self) -> int:
        """Calculate risk score for this audit event (0-100)"""
        base_score = 0
        
        # High-risk actions
        high_risk_actions = [
            AuditAction.USER_DELETE,
            AuditAction.USER_ROLE_CHANGE,
            AuditAction.SYSTEM_CONFIG_CHANGE,
            AuditAction.MODEL_DEPLOY,
            AuditAction.DATA_EXPORT,
            AuditAction.BULK_OPERATION
        ]
        
        if self.action in high_risk_actions:
            base_score += 30
        
        # Security-relevant actions
        if self.is_security_relevant:
            base_score += 20
        
        # Failed actions are riskier
        if self.is_failed:
            base_score += 15
        
        # Actions requiring investigation
        if self.requires_investigation:
            base_score += 25
        
        # Severity-based scoring
        severity_scores = {
            "CRITICAL": 25,
            "ERROR": 15,
            "WARNING": 10,
            "INFO": 5,
            "DEBUG": 0
        }
        base_score += severity_scores.get(self.severity, 0)
        
        return min(100, base_score)

class AuditLogSummary(Base):
    """
    Daily summary of audit log activities for performance and reporting
    """
    
    __tablename__ = "audit_log_summaries"
    
    # Primary fields
    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime(timezone=True), nullable=False, index=True)
    
    # User activity summary
    total_actions = Column(Integer, default=0, nullable=False)
    unique_users = Column(Integer, default=0, nullable=False)
    unique_ip_addresses = Column(Integer, default=0, nullable=False)
    
    # Action breakdown
    successful_actions = Column(Integer, default=0, nullable=False)
    failed_actions = Column(Integer, default=0, nullable=False)
    security_actions = Column(Integer, default=0, nullable=False)
    
    # Risk assessment
    high_risk_events = Column(Integer, default=0, nullable=False)
    investigation_required = Column(Integer, default=0, nullable=False)
    
    # Action type counts (stored as JSON)
    action_counts = Column(JSON, nullable=True)
    user_activity = Column(JSON, nullable=True)  # Top active users
    ip_activity = Column(JSON, nullable=True)  # Top active IP addresses
    
    # Timing information
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    def __repr__(self) -> str:
        return f"<AuditLogSummary(id={self.id}, date='{self.date.date()}', total_actions={self.total_actions})>"
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate percentage"""
        if self.total_actions == 0:
            return 0.0
        return (self.successful_actions / self.total_actions) * 100
    
    @property
    def failure_rate(self) -> float:
        """Calculate failure rate percentage"""
        if self.total_actions == 0:
            return 0.0
        return (self.failed_actions / self.total_actions) * 100
    
    @property
    def security_activity_percentage(self) -> float:
        """Calculate percentage of security-related actions"""
        if self.total_actions == 0:
            return 0.0
        return (self.security_actions / self.total_actions) * 100

class SecurityEvent(Base):
    """
    High-priority security events that require special attention
    """
    
    __tablename__ = "security_events"
    
    # Primary fields
    id = Column(Integer, primary_key=True, index=True)
    
    # Event classification
    event_type = Column(String(50), nullable=False, index=True)  # failed_login_spike, suspicious_pattern, etc.
    severity = Column(String(20), nullable=False)  # LOW, MEDIUM, HIGH, CRITICAL
    status = Column(String(20), default="OPEN", nullable=False)  # OPEN, INVESTIGATING, RESOLVED, FALSE_POSITIVE
    
    # Event details
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    
    # Related entities
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    related_audit_log_ids = Column(JSON, nullable=True)  # Array of related audit log IDs
    affected_resources = Column(JSON, nullable=True)  # Resources affected by this event
    
    # Detection and response
    detected_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    detected_by = Column(String(50), nullable=False)  # SYSTEM, USER, ADMIN
    
    # Investigation tracking
    assigned_to_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    investigated_at = Column(DateTime(timezone=True), nullable=True)
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    resolution_notes = Column(Text, nullable=True)
    
    # Risk assessment
    risk_score = Column(Integer, default=0, nullable=False)  # 0-100
    potential_impact = Column(Text, nullable=True)
    recommended_actions = Column(JSON, nullable=True)  # Array of recommended actions
    
    # Relationships
    user = relationship("User", foreign_keys=[user_id], backref="security_events")
    assigned_to = relationship("User", foreign_keys=[assigned_to_user_id], backref="assigned_security_events")
    
    def __repr__(self) -> str:
        return f"<SecurityEvent(id={self.id}, type='{self.event_type}', severity='{self.severity}')>"
    
    @property
    def is_open(self) -> bool:
        """Check if the security event is still open"""
        return self.status == "OPEN"
    
    @property
    def is_resolved(self) -> bool:
        """Check if the security event is resolved"""
        return self.status == "RESOLVED"
    
    @property
    def resolution_time_hours(self) -> Optional[float]:
        """Get resolution time in hours"""
        if not self.resolved_at:
            return None
        
        duration = self.resolved_at - self.detected_at
        return duration.total_seconds() / 3600.0
    
    def assign_to_user(self, user_id: int) -> None:
        """Assign this security event to a user for investigation"""
        self.assigned_to_user_id = user_id
        if self.status == "OPEN":
            self.status = "INVESTIGATING"
    
    def resolve(self, resolution_notes: str, resolved_by_user_id: int) -> None:
        """Mark this security event as resolved"""
        self.status = "RESOLVED"
        self.resolved_at = datetime.utcnow()
        self.resolution_notes = resolution_notes

# Index definitions for better query performance
from sqlalchemy import Index

# Audit log indexes
Index('idx_audit_action_timestamp', AuditLog.action, AuditLog.timestamp)
Index('idx_audit_user_timestamp', AuditLog.user_id, AuditLog.timestamp)
Index('idx_audit_security_timestamp', AuditLog.is_security_relevant, AuditLog.timestamp)
Index('idx_audit_result_severity', AuditLog.result, AuditLog.severity)
Index('idx_audit_ip_timestamp', AuditLog.ip_address, AuditLog.timestamp)

# Audit summary indexes
Index('idx_audit_summary_date', AuditLogSummary.date)

# Security event indexes
Index('idx_security_event_type_severity', SecurityEvent.event_type, SecurityEvent.severity)
Index('idx_security_event_status_detected', SecurityEvent.status, SecurityEvent.detected_at)
Index('idx_security_event_assigned_status', SecurityEvent.assigned_to_user_id, SecurityEvent.status) 