"""
AI model configuration and monitoring models
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum, Text, Float, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional, Dict, Any

from backend.core.database import Base

class ModelType(PyEnum):
    """AI model type enumeration"""
    DETECTION = "detection"
    EXPLANATION = "explanation"
    PREPROCESSING = "preprocessing"
    POSTPROCESSING = "postprocessing"

class ModelStatus(PyEnum):
    """AI model status enumeration"""
    LOADING = "loading"
    READY = "ready"
    ERROR = "error"
    UPDATING = "updating"
    DISABLED = "disabled"
    RETIRED = "retired"

class AIModelConfig(Base):
    """
    AI model configuration and metadata
    """
    
    __tablename__ = "ai_model_configs"
    
    # Primary fields
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    display_name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    
    # Model classification
    model_type = Column(Enum(ModelType), nullable=False, index=True)
    version = Column(String(50), nullable=False)
    
    # Model file paths and configuration
    model_path = Column(String(500), nullable=True)
    config_path = Column(String(500), nullable=True)
    tokenizer_path = Column(String(500), nullable=True)
    
    # Model parameters
    parameters = Column(JSON, nullable=True)  # Model-specific parameters
    hardware_requirements = Column(JSON, nullable=True)  # GPU memory, CPU requirements
    
    # Status and health
    status = Column(Enum(ModelStatus), default=ModelStatus.LOADING, nullable=False)
    is_enabled = Column(Boolean, default=True, nullable=False)
    is_default = Column(Boolean, default=False, nullable=False)
    
    # Performance metrics
    last_health_check = Column(DateTime(timezone=True), nullable=True)
    average_response_time_ms = Column(Float, nullable=True)
    success_rate = Column(Float, nullable=True)  # 0.0 to 1.0
    throughput_per_hour = Column(Integer, nullable=True)
    
    # Resource usage
    memory_usage_mb = Column(Integer, nullable=True)
    gpu_memory_usage_mb = Column(Integer, nullable=True)
    cpu_usage_percent = Column(Float, nullable=True)
    
    # Load balancing and scaling
    max_concurrent_requests = Column(Integer, default=1, nullable=False)
    current_load = Column(Integer, default=0, nullable=False)
    priority = Column(Integer, default=100, nullable=False)  # Higher priority = higher number
    
    # Lifecycle management
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    deployed_at = Column(DateTime(timezone=True), nullable=True)
    last_used = Column(DateTime(timezone=True), nullable=True)
    
    # Maintenance
    maintenance_schedule = Column(JSON, nullable=True)  # Scheduled maintenance windows
    next_update_check = Column(DateTime(timezone=True), nullable=True)
    auto_update_enabled = Column(Boolean, default=False, nullable=False)
    
    # Created/managed by
    created_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # Relationships
    created_by = relationship("User", backref="ai_model_configs")
    
    def __repr__(self) -> str:
        return f"<AIModelConfig(id={self.id}, name='{self.name}', type='{self.model_type.value}')>"
    
    @property
    def is_healthy(self) -> bool:
        """Check if the model is healthy based on recent metrics"""
        if self.status != ModelStatus.READY:
            return False
        
        # Check if success rate is acceptable (>90%)
        if self.success_rate is not None and self.success_rate < 0.9:
            return False
        
        # Check if last health check was recent (within 1 hour)
        if self.last_health_check:
            time_since_check = datetime.utcnow() - self.last_health_check
            if time_since_check.total_seconds() > 3600:  # 1 hour
                return False
        
        return True
    
    @property
    def load_percentage(self) -> float:
        """Get current load as percentage of max capacity"""
        if self.max_concurrent_requests == 0:
            return 100.0
        return (self.current_load / self.max_concurrent_requests) * 100
    
    @property
    def is_overloaded(self) -> bool:
        """Check if the model is currently overloaded"""
        return self.current_load >= self.max_concurrent_requests
    
    def update_health_metrics(
        self, 
        response_time_ms: float, 
        success: bool, 
        memory_usage_mb: Optional[int] = None,
        gpu_memory_usage_mb: Optional[int] = None,
        cpu_usage_percent: Optional[float] = None
    ) -> None:
        """Update health metrics after a model operation"""
        
        # Update average response time (exponential moving average)
        if self.average_response_time_ms is None:
            self.average_response_time_ms = response_time_ms
        else:
            # 90% weight on previous average, 10% on new value
            self.average_response_time_ms = (self.average_response_time_ms * 0.9) + (response_time_ms * 0.1)
        
        # Update success rate (exponential moving average)
        success_value = 1.0 if success else 0.0
        if self.success_rate is None:
            self.success_rate = success_value
        else:
            # 95% weight on previous rate, 5% on new value
            self.success_rate = (self.success_rate * 0.95) + (success_value * 0.05)
        
        # Update resource usage if provided
        if memory_usage_mb is not None:
            self.memory_usage_mb = memory_usage_mb
        if gpu_memory_usage_mb is not None:
            self.gpu_memory_usage_mb = gpu_memory_usage_mb
        if cpu_usage_percent is not None:
            self.cpu_usage_percent = cpu_usage_percent
        
        # Update timestamps
        self.last_health_check = datetime.utcnow()
        self.last_used = datetime.utcnow()
    
    def increment_load(self) -> bool:
        """Increment current load, return True if successful, False if overloaded"""
        if self.current_load >= self.max_concurrent_requests:
            return False
        self.current_load += 1
        return True
    
    def decrement_load(self) -> None:
        """Decrement current load"""
        if self.current_load > 0:
            self.current_load -= 1

class ModelPerformanceMetric(Base):
    """
    Historical performance metrics for AI models
    """
    
    __tablename__ = "model_performance_metrics"
    
    # Primary fields
    id = Column(Integer, primary_key=True, index=True)
    model_config_id = Column(Integer, ForeignKey("ai_model_configs.id"), nullable=False)
    
    # Timestamp and aggregation
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)
    aggregation_period = Column(String(20), default="HOURLY", nullable=False)  # HOURLY, DAILY, WEEKLY
    
    # Performance metrics
    total_requests = Column(Integer, default=0, nullable=False)
    successful_requests = Column(Integer, default=0, nullable=False)
    failed_requests = Column(Integer, default=0, nullable=False)
    
    # Timing metrics
    average_response_time_ms = Column(Float, nullable=True)
    min_response_time_ms = Column(Float, nullable=True)
    max_response_time_ms = Column(Float, nullable=True)
    p95_response_time_ms = Column(Float, nullable=True)  # 95th percentile
    p99_response_time_ms = Column(Float, nullable=True)  # 99th percentile
    
    # Resource usage metrics
    average_memory_usage_mb = Column(Float, nullable=True)
    peak_memory_usage_mb = Column(Integer, nullable=True)
    average_gpu_memory_usage_mb = Column(Float, nullable=True)
    peak_gpu_memory_usage_mb = Column(Integer, nullable=True)
    average_cpu_usage_percent = Column(Float, nullable=True)
    peak_cpu_usage_percent = Column(Float, nullable=True)
    
    # Load metrics
    average_concurrent_requests = Column(Float, nullable=True)
    peak_concurrent_requests = Column(Integer, nullable=True)
    overload_incidents = Column(Integer, default=0, nullable=False)
    
    # Error analysis
    error_types = Column(JSON, nullable=True)  # Breakdown of error types
    timeout_count = Column(Integer, default=0, nullable=False)
    
    # Model-specific metrics (stored as JSON for flexibility)
    custom_metrics = Column(JSON, nullable=True)
    
    # Relationships
    model_config = relationship("AIModelConfig", backref="performance_metrics")
    
    def __repr__(self) -> str:
        return f"<ModelPerformanceMetric(id={self.id}, model_id={self.model_config_id}, timestamp='{self.timestamp}')>"
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate percentage"""
        if self.total_requests == 0:
            return 0.0
        return (self.successful_requests / self.total_requests) * 100
    
    @property
    def failure_rate(self) -> float:
        """Calculate failure rate percentage"""
        if self.total_requests == 0:
            return 0.0
        return (self.failed_requests / self.total_requests) * 100
    
    @property
    def throughput_per_hour(self) -> float:
        """Calculate throughput per hour based on aggregation period"""
        if self.aggregation_period == "HOURLY":
            return float(self.total_requests)
        elif self.aggregation_period == "DAILY":
            return float(self.total_requests) / 24
        elif self.aggregation_period == "WEEKLY":
            return float(self.total_requests) / (24 * 7)
        else:
            return float(self.total_requests)

class ModelDeployment(Base):
    """
    Model deployment history and rollback information
    """
    
    __tablename__ = "model_deployments"
    
    # Primary fields
    id = Column(Integer, primary_key=True, index=True)
    model_config_id = Column(Integer, ForeignKey("ai_model_configs.id"), nullable=False)
    
    # Deployment details
    version = Column(String(50), nullable=False)
    deployment_type = Column(String(20), nullable=False)  # INITIAL, UPDATE, ROLLBACK, HOTFIX
    
    # Status tracking
    status = Column(String(20), default="DEPLOYING", nullable=False)  # DEPLOYING, DEPLOYED, FAILED, ROLLED_BACK
    
    # Deployment process
    started_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    deployed_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Configuration and changes
    configuration_snapshot = Column(JSON, nullable=True)  # Snapshot of configuration at deployment
    changes_summary = Column(Text, nullable=True)
    rollback_plan = Column(Text, nullable=True)
    
    # Validation and testing
    pre_deployment_tests = Column(JSON, nullable=True)  # Test results before deployment
    post_deployment_validation = Column(JSON, nullable=True)  # Validation results after deployment
    
    # Monitoring and alerts
    monitoring_enabled = Column(Boolean, default=True, nullable=False)
    alert_thresholds = Column(JSON, nullable=True)  # Custom alert thresholds for this deployment
    
    # Performance baseline
    baseline_metrics = Column(JSON, nullable=True)  # Expected performance metrics
    
    # Rollback information
    can_rollback = Column(Boolean, default=True, nullable=False)
    previous_deployment_id = Column(Integer, ForeignKey("model_deployments.id"), nullable=True)
    rollback_reason = Column(Text, nullable=True)
    
    # Relationships
    model_config = relationship("AIModelConfig", backref="deployments")
    deployed_by = relationship("User", backref="model_deployments")
    previous_deployment = relationship("ModelDeployment", remote_side=[id], backref="rollback_deployments")
    
    def __repr__(self) -> str:
        return f"<ModelDeployment(id={self.id}, model_id={self.model_config_id}, version='{self.version}')>"
    
    @property
    def deployment_duration_minutes(self) -> Optional[float]:
        """Get deployment duration in minutes"""
        if not self.completed_at:
            return None
        
        duration = self.completed_at - self.started_at
        return duration.total_seconds() / 60.0
    
    @property
    def is_successful(self) -> bool:
        """Check if deployment was successful"""
        return self.status == "DEPLOYED"
    
    @property
    def is_active(self) -> bool:
        """Check if this is the active deployment"""
        # This would need to be determined by checking if this is the latest successful deployment
        return self.is_successful and self.status not in ["ROLLED_BACK"]
    
    def mark_completed(self, success: bool, validation_results: Optional[Dict[str, Any]] = None) -> None:
        """Mark deployment as completed"""
        self.completed_at = datetime.utcnow()
        self.status = "DEPLOYED" if success else "FAILED"
        if validation_results:
            self.post_deployment_validation = validation_results
    
    def rollback(self, user_id: int, reason: str) -> None:
        """Mark this deployment as rolled back"""
        self.status = "ROLLED_BACK"
        self.rollback_reason = reason

# Index definitions for better query performance
from sqlalchemy import Index

# AI model config indexes
Index('idx_model_config_type_status', AIModelConfig.model_type, AIModelConfig.status)
Index('idx_model_config_enabled_priority', AIModelConfig.is_enabled, AIModelConfig.priority)
Index('idx_model_config_health_check', AIModelConfig.last_health_check)

# Performance metrics indexes  
Index('idx_performance_model_timestamp', ModelPerformanceMetric.model_config_id, ModelPerformanceMetric.timestamp)
Index('idx_performance_aggregation_timestamp', ModelPerformanceMetric.aggregation_period, ModelPerformanceMetric.timestamp)

# Deployment indexes
Index('idx_deployment_model_started', ModelDeployment.model_config_id, ModelDeployment.started_at)
Index('idx_deployment_status_started', ModelDeployment.status, ModelDeployment.started_at) 