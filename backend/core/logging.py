"""
Logging configuration for the Intelligent Security Policy Center
Structured logging with security audit capabilities
"""

import logging
import logging.handlers
import json
import sys
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path

from .config import get_settings

settings = get_settings()

class SecurityAuditFormatter(logging.Formatter):
    """
    Custom formatter for security audit logs
    Includes structured fields for security events
    """
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record with security audit structure"""
        
        # Base log data
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        
        # Add security-specific fields if present
        if hasattr(record, "user_id"):
            log_data["user_id"] = record.user_id
        
        if hasattr(record, "ip_address"):
            log_data["ip_address"] = record.ip_address
        
        if hasattr(record, "action"):
            log_data["action"] = record.action
        
        if hasattr(record, "resource"):
            log_data["resource"] = record.resource
        
        if hasattr(record, "result"):
            log_data["result"] = record.result
        
        if hasattr(record, "extra_data"):
            log_data["extra_data"] = record.extra_data
        
        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        return json.dumps(log_data, ensure_ascii=False)

class StructuredFormatter(logging.Formatter):
    """
    Structured JSON formatter for application logs
    """
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as structured JSON"""
        
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        
        # Add any extra fields
        for key, value in record.__dict__.items():
            if key not in ["name", "msg", "args", "levelname", "levelno", 
                          "pathname", "filename", "module", "lineno", 
                          "funcName", "created", "msecs", "relativeCreated",
                          "thread", "threadName", "processName", "process",
                          "getMessage", "exc_info", "exc_text", "stack_info"]:
                log_data[key] = value
        
        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        return json.dumps(log_data, ensure_ascii=False)

def setup_logging() -> None:
    """
    Setup application logging configuration
    """
    
    # Root logger configuration
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, settings.LOG_LEVEL.upper()))
    
    # Clear any existing handlers
    root_logger.handlers.clear()
    
    # Console handler with structured formatting
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, settings.LOG_LEVEL.upper()))
    
    if settings.DEBUG:
        # Human-readable format for development
        console_formatter = logging.Formatter(
            fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
    else:
        # Structured JSON format for production
        console_formatter = StructuredFormatter()
    
    console_handler.setFormatter(console_formatter)
    root_logger.addHandler(console_handler)
    
    # File handler if log file is specified
    if settings.LOG_FILE:
        log_path = Path(settings.LOG_FILE)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.handlers.RotatingFileHandler(
            filename=settings.LOG_FILE,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5,
            encoding="utf-8"
        )
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(StructuredFormatter())
        root_logger.addHandler(file_handler)
    
    # Security audit logger
    security_logger = logging.getLogger("security_audit")
    security_logger.setLevel(logging.INFO)
    
    # Security audit file handler
    security_log_path = Path("logs/security_audit.log")
    security_log_path.parent.mkdir(parents=True, exist_ok=True)
    
    security_handler = logging.handlers.RotatingFileHandler(
        filename=security_log_path,
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=10,
        encoding="utf-8"
    )
    security_handler.setLevel(logging.INFO)
    security_handler.setFormatter(SecurityAuditFormatter())
    security_logger.addHandler(security_handler)
    
    # AI model logger
    ai_logger = logging.getLogger("ai_models")
    ai_logger.setLevel(logging.INFO)
    
    # Silence some noisy loggers in production
    if not settings.DEBUG:
        logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
        logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)

class SecurityAuditLogger:
    """
    Security audit logging utilities
    """
    
    def __init__(self):
        self.logger = logging.getLogger("security_audit")
    
    def log_user_action(
        self,
        user_id: int,
        action: str,
        resource: str,
        result: str,
        ip_address: Optional[str] = None,
        extra_data: Optional[Dict[str, Any]] = None
    ):
        """
        Log a user security action
        """
        self.logger.info(
            f"User action: {action} on {resource}",
            extra={
                "user_id": user_id,
                "action": action,
                "resource": resource,
                "result": result,
                "ip_address": ip_address,
                "extra_data": extra_data or {}
            }
        )
    
    def log_authentication_attempt(
        self,
        email: str,
        success: bool,
        ip_address: Optional[str] = None,
        failure_reason: Optional[str] = None
    ):
        """
        Log authentication attempt
        """
        result = "SUCCESS" if success else "FAILURE"
        message = f"Authentication attempt for {email}: {result}"
        
        extra_data = {"email": email}
        if failure_reason:
            extra_data["failure_reason"] = failure_reason
        
        self.logger.info(
            message,
            extra={
                "action": "AUTHENTICATION",
                "resource": "USER_LOGIN",
                "result": result,
                "ip_address": ip_address,
                "extra_data": extra_data
            }
        )
    
    def log_ai_analysis(
        self,
        user_id: int,
        analysis_type: str,
        result: str,
        confidence: float,
        processing_time: float,
        model_version: str
    ):
        """
        Log AI analysis action
        """
        self.logger.info(
            f"AI analysis: {analysis_type}",
            extra={
                "user_id": user_id,
                "action": "AI_ANALYSIS",
                "resource": analysis_type,
                "result": result,
                "extra_data": {
                    "confidence": confidence,
                    "processing_time": processing_time,
                    "model_version": model_version
                }
            }
        )
    
    def log_blacklist_modification(
        self,
        user_id: int,
        action: str,
        domain_or_ip: str,
        reason: str,
        ip_address: Optional[str] = None
    ):
        """
        Log blacklist modification
        """
        self.logger.info(
            f"Blacklist {action}: {domain_or_ip}",
            extra={
                "user_id": user_id,
                "action": f"BLACKLIST_{action.upper()}",
                "resource": domain_or_ip,
                "result": "SUCCESS",
                "ip_address": ip_address,
                "extra_data": {"reason": reason}
            }
        )
    
    def log_appeal_action(
        self,
        user_id: int,
        action: str,
        appeal_id: int,
        domain_or_ip: str,
        decision: Optional[str] = None,
        reason: Optional[str] = None
    ):
        """
        Log appeal-related action
        """
        self.logger.info(
            f"Appeal {action}: {domain_or_ip}",
            extra={
                "user_id": user_id,
                "action": f"APPEAL_{action.upper()}",
                "resource": f"APPEAL_{appeal_id}",
                "result": decision or "PENDING",
                "extra_data": {
                    "domain_or_ip": domain_or_ip,
                    "reason": reason
                }
            }
        )

class AIModelLogger:
    """
    AI model performance and error logging
    """
    
    def __init__(self):
        self.logger = logging.getLogger("ai_models")
    
    def log_model_load(self, model_name: str, success: bool, load_time: float):
        """Log model loading event"""
        status = "SUCCESS" if success else "FAILURE"
        self.logger.info(
            f"Model load {status}: {model_name} ({load_time:.2f}s)",
            extra={
                "model_name": model_name,
                "action": "MODEL_LOAD",
                "status": status,
                "load_time": load_time
            }
        )
    
    def log_prediction(
        self, 
        model_name: str, 
        prediction: str, 
        confidence: float, 
        processing_time: float
    ):
        """Log model prediction"""
        self.logger.info(
            f"Prediction: {model_name} -> {prediction} ({confidence:.3f})",
            extra={
                "model_name": model_name,
                "action": "PREDICTION",
                "prediction": prediction,
                "confidence": confidence,
                "processing_time": processing_time
            }
        )
    
    def log_model_error(self, model_name: str, error: str, context: Dict[str, Any]):
        """Log model error"""
        self.logger.error(
            f"Model error: {model_name} - {error}",
            extra={
                "model_name": model_name,
                "action": "MODEL_ERROR",
                "error": error,
                "context": context
            }
        )

# Global logger instances
security_audit_logger = SecurityAuditLogger()
ai_model_logger = AIModelLogger()

# Export commonly used items
__all__ = [
    "setup_logging",
    "SecurityAuditLogger",
    "AIModelLogger", 
    "security_audit_logger",
    "ai_model_logger"
] 