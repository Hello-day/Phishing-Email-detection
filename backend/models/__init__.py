"""
Database models package
Imports all models to ensure they are registered with SQLAlchemy
"""

# Import all models to register them with SQLAlchemy
from backend.models.user import User, UserRole, UserStatus, UserSession
from backend.models.security import (
    ThreatEntry,
    WhitelistEntry,
    EmailAnalysis,
    UserAppeal,
    ThreatLevel,
    AnalysisStatus,
    AppealType,
    AppealStatus
)
from backend.models.audit import AuditLog, AuditAction
from backend.models.ai_model import (
    AIModelConfig,
    ModelType,
    ModelStatus,
    ModelPerformanceMetric
)

# Export all models
__all__ = [
    # User models
    "User",
    "UserRole", 
    "UserStatus",
    "UserSession",
    
    # Security models
    "ThreatEntry",
    "WhitelistEntry",
    "EmailAnalysis",
    "UserAppeal",
    "ThreatLevel",
    "AnalysisStatus",
    "AppealType",
    "AppealStatus",
    
    # Audit models
    "AuditLog",
    "AuditAction",
    
    # AI model configuration
    "AIModelConfig",
    "ModelType",
    "ModelStatus", 
    "ModelPerformanceMetric"
] 