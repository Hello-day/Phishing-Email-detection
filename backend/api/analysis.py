"""
Email Analysis API endpoints
Integration with AI services for phishing detection and explanation
"""

import asyncio
import sys
import os
from typing import Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, Field

# Add AI services to path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'ai-services'))

from backend.core.database import get_db
from backend.core.security import get_current_user
from backend.core.permissions import require_permission, RolePermissions, get_permission_checker, PermissionChecker
from backend.models.user import User
from backend.models.security import EmailAnalysis, AnalysisStatus, ThreatLevel
from backend.services.user_service import UserService
from backend.models.audit import AuditAction

# AI Services imports
try:
    from orchestration.model_router import (
        AIModelOrchestrator, 
        ProcessingStrategy, 
        create_orchestrator_sync
    )
except ImportError as e:
    print(f"Warning: AI services not available: {e}")
    AIModelOrchestrator = None

router = APIRouter()

# Global orchestrator instance
_orchestrator: Optional[AIModelOrchestrator] = None

async def get_ai_orchestrator() -> AIModelOrchestrator:
    """Get or create AI orchestrator instance"""
    global _orchestrator

    if _orchestrator is None or not _orchestrator.is_initialized:
        try:
            # Create orchestrator without auto-initialization (to avoid asyncio.run issue)
            _orchestrator = create_orchestrator_sync(
                detection_model_path="./Llama-Phishsense-1B",
                explanation_model_path="./Llama-3.2-1B-Pure",
                device=None,  # Auto-detect
                auto_initialize=False  # We'll initialize manually
            )

            # Initialize asynchronously
            if not _orchestrator.is_initialized:
                success = await _orchestrator.initialize()
                if not success:
                    raise HTTPException(
                        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                        detail="AI models are not available"
                    )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Failed to initialize AI models: {str(e)}"
            )

    return _orchestrator

# Request/Response Models
class EmailAnalysisRequest(BaseModel):
    email_content: str = Field(..., min_length=10, max_length=50000)
    include_explanation: bool = True
    explanation_type: str = Field(default="detailed", pattern="^(detailed|concise|structured)$")
    store_result: bool = True

class EmailAnalysisResponse(BaseModel):
    analysis_id: Optional[int] = None
    is_phishing: bool
    confidence: float
    threat_level: str
    risk_level: str
    processing_time: float
    
    # Detection details
    keywords: list[str] = []
    recommendations: list[str] = []
    
    # AI explanation
    explanation: Optional[str] = None
    explanation_type: Optional[str] = None
    
    # Model metadata
    model_versions: dict = {}
    quality_score: Optional[float] = None
    
    # Processing info
    strategy_used: str
    timestamp: Any

class AnalysisHistoryResponse(BaseModel):
    analyses: list[dict]
    total_count: int
    page: int
    page_size: int

class SystemStatusResponse(BaseModel):
    ai_models_available: bool
    models_status: dict
    system_load: dict
    performance_metrics: dict

@router.post("/analyze", response_model=EmailAnalysisResponse)
async def analyze_email(
    request: EmailAnalysisRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    permissions: PermissionChecker = Depends(get_permission_checker),
    db: AsyncSession = Depends(get_db)
):
    """
    Analyze email content for phishing threats with AI explanation
    """
    # Check permissions
    if not permissions.can(RolePermissions.CAN_ANALYZE_EMAIL):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to analyze emails"
        )

    orchestrator = await get_ai_orchestrator()
    user_service = UserService(db)
    
    try:
        # Perform AI analysis
        result = await orchestrator.analyze_email(
            email_text=request.email_content,
            strategy=ProcessingStrategy.HYBRID,
            include_explanation=request.include_explanation,
            explanation_type=request.explanation_type
        )
        
        # Create response
        response = EmailAnalysisResponse(
            is_phishing=result.is_phishing,
            confidence=result.confidence,
            threat_level="PHISHING EMAIL" if result.is_phishing else "LEGITIMATE EMAIL",
            risk_level=_get_risk_level(result.is_phishing, result.confidence),
            processing_time=result.total_processing_time,
            keywords=getattr(result, 'keywords', []),
            recommendations=[result.recommendation] if result.recommendation else [],
            explanation=(
                result.explanation_result.explanation_text 
                if result.explanation_result else None
            ),
            explanation_type=request.explanation_type if result.explanation_result else None,
            model_versions=result.model_versions,
            quality_score=result.overall_quality_score,
            strategy_used=ProcessingStrategy.HYBRID.value,
            timestamp=result.created_at if hasattr(result, 'created_at') else None
        )
        
        # Store analysis result if requested
        if request.store_result:
            background_tasks.add_task(
                _store_analysis_result,
                db, current_user.id, request, result, response
            )
            
        # Log analysis event
        background_tasks.add_task(
            _log_analysis_audit,
            db, current_user.id, result.is_phishing, result.confidence
        )
        
        return response
        
    except Exception as e:
        # Log analysis error
        await user_service.log_audit_event(
            user_id=current_user.id,
            action=AuditAction.EMAIL_ANALYSIS,
            details={
                "status": "error",
                "error": str(e),
                "email_length": len(request.email_content)
            }
        )
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {str(e)}"
        )

@router.get("/history", response_model=AnalysisHistoryResponse)
async def get_analysis_history(
    page: int = 1,
    page_size: int = 20,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user's email analysis history
    """
    user_service = UserService(db)
    
    try:
        # Query user's analysis history
        query = select(EmailAnalysis).where(EmailAnalysis.user_id == current_user.id)

        # Get total count
        count_query = select(func.count()).select_from(
            query.subquery()
        )
        result = await db.execute(count_query)
        total_count = result.scalar()

        # Apply pagination and ordering
        query = query.order_by(EmailAnalysis.created_at.desc())
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)

        result = await db.execute(query)
        analyses = result.scalars().all()

        # Convert to response format
        analysis_list = []
        for analysis in analyses:
            analysis_dict = {
                "id": analysis.id,
                "is_phishing": analysis.is_phishing,
                "confidence": analysis.confidence_score,
                "threat_level": analysis.threat_level.value,
                "risk_level": _get_risk_level(analysis.is_phishing, analysis.confidence_score),
                "processing_time": analysis.analysis_duration_seconds or 0,
                "timestamp": analysis.created_at,
                "email_subject": analysis.email_subject,
                "sender_domain": analysis.sender_domain,
                "keywords": analysis.keywords or [],
                "has_explanation": bool(analysis.ai_explanation)
            }
            analysis_list.append(analysis_dict)

        return AnalysisHistoryResponse(
            analyses=analysis_list,
            total_count=total_count,
            page=page,
            page_size=page_size
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve analysis history: {str(e)}"
        )

@router.get("/status", response_model=SystemStatusResponse)
async def get_system_status(
    current_user: User = Depends(get_current_user)
):
    """
    Get AI system status and performance metrics
    """
    try:
        orchestrator = await get_ai_orchestrator()
        
        # Get system status
        status_info = orchestrator.get_system_status()
        performance_stats = orchestrator.get_performance_stats()
        
        return SystemStatusResponse(
            ai_models_available=orchestrator.is_initialized,
            models_status=status_info,
            system_load={
                "total_requests": performance_stats.get("total_requests", 0),
                "current_load": "normal"  # TODO: Calculate actual load
            },
            performance_metrics=performance_stats
        )
        
    except Exception as e:
        return SystemStatusResponse(
            ai_models_available=False,
            models_status={"error": str(e)},
            system_load={"status": "unavailable"},
            performance_metrics={}
        )

@router.get("/models/performance")
async def get_models_performance(
    current_user: User = Depends(get_current_user)
):
    """
    Get detailed AI models performance analysis (Admin only)
    """
    if current_user.role.value not in ["admin", "super_admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    try:
        orchestrator = await get_ai_orchestrator()
        
        # Get performance monitor
        performance_monitor = orchestrator.performance_monitor
        
        # Get comprehensive performance summary
        summary = performance_monitor.get_performance_summary(hours=24)
        recommendations = performance_monitor.get_optimization_recommendations()
        
        return {
            "performance_summary": summary,
            "optimization_recommendations": recommendations,
            "system_health": "healthy" if orchestrator.is_initialized else "degraded"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get performance data: {str(e)}"
        )

# Helper functions
def _get_risk_level(is_phishing: bool, confidence: float) -> str:
    """Get human-readable risk level"""
    if not is_phishing:
        return "SAFE" if confidence > 0.8 else "LOW RISK"
    else:
        if confidence > 0.8:
            return "HIGH RISK"
        elif confidence > 0.6:
            return "MEDIUM RISK"
        else:
            return "LOW-MEDIUM RISK"

async def _store_analysis_result(
    db: AsyncSession,
    user_id: int,
    request: EmailAnalysisRequest,
    ai_result: Any,
    response: EmailAnalysisResponse
):
    """Store analysis result in database (background task)"""
    try:
        import hashlib
        from datetime import datetime

        # Create content hash for privacy
        content_hash = hashlib.sha256(request.email_content.encode()).hexdigest()

        # Extract email subject if available
        email_subject = None
        sender_domain = None
        if "Subject:" in request.email_content:
            lines = request.email_content.split('\n')
            for line in lines:
                if line.strip().startswith("Subject:"):
                    email_subject = line.replace("Subject:", "").strip()[:255]
                    break

        # Determine threat level
        threat_level = ThreatLevel.HIGH if response.is_phishing and response.confidence > 0.8 else \
                      ThreatLevel.MEDIUM if response.is_phishing and response.confidence > 0.6 else \
                      ThreatLevel.LOW if response.is_phishing else ThreatLevel.SAFE

        # Create analysis record
        analysis = EmailAnalysis(
            user_id=user_id,
            content_hash=content_hash,
            email_subject=email_subject,
            sender_domain=sender_domain,
            is_phishing=response.is_phishing,
            confidence_score=response.confidence,
            threat_level=threat_level,
            detection_model_version=response.model_versions.get('detection', 'unknown'),
            explanation_model_version=response.model_versions.get('explanation', 'unknown'),
            ai_explanation=response.explanation,
            detected_features={"keywords": response.keywords},
            keywords=response.keywords,
            analysis_status=AnalysisStatus.COMPLETED,
            processing_time_ms=int(response.processing_time * 1000),
            created_at=datetime.utcnow(),
            completed_at=datetime.utcnow()
        )

        db.add(analysis)
        await db.commit()

        # Update response with analysis ID
        response.analysis_id = analysis.id

    except Exception as e:
        print(f"Failed to store analysis result: {e}")
        await db.rollback()

async def _log_analysis_audit(
    db: AsyncSession,
    user_id: int,
    is_phishing: bool,
    confidence: float
):
    """Log analysis audit event (background task)"""
    try:
        user_service = UserService(db)
        await user_service.log_audit_event(
            user_id=user_id,
            action=AuditAction.EMAIL_ANALYSIS,
            details={
                "result": "phishing" if is_phishing else "legitimate",
                "confidence": confidence,
                "status": "success"
            }
        )
    except Exception as e:
        print(f"Failed to log analysis audit: {e}") 