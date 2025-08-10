"""
AI Model Orchestration Router

This module implements the central orchestration logic for the dual-model architecture:
- Local Model: Phishsense-1B for fast, accurate detection
- Explanation Model: Llama-3.2-1B-Instruct for Chain-of-Thought explanations

Key Features:
- Intelligent model routing and coordination
- Performance monitoring and optimization
- Fallback mechanisms and error handling
- Comprehensive result aggregation
"""

import asyncio
import logging
import time
from typing import Dict, Any, Optional, Tuple, List
from dataclasses import dataclass, asdict
from enum import Enum
import sys
import os

# Add parent directories to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from detection.local_detector import LocalPhishingDetector, DetectionResult, create_local_detector
from explanation.cot_generator import ChainOfThoughtGenerator, ExplanationResult, create_cot_generator

# Import performance monitoring
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'orchestration'))
from performance_monitor import get_performance_monitor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ProcessingStrategy(Enum):
    """
    Processing strategy options for the orchestrator
    """
    DETECTION_ONLY = "detection_only"          # Only run detection
    EXPLANATION_ONLY = "explanation_only"      # Only generate explanation
    SEQUENTIAL = "sequential"                  # Detection → Explanation
    HYBRID = "hybrid"                         # Optimized dual-model processing
    FALLBACK = "fallback"                     # Basic rule-based processing


@dataclass
class OrchestrationResult:
    """
    Complete analysis result from the orchestrator
    """
    # Core results
    is_phishing: bool
    confidence: float
    
    # Detection details
    detection_result: Optional[DetectionResult] = None
    explanation_result: Optional[ExplanationResult] = None
    
    # Processing metadata
    total_processing_time: float = 0.0
    processing_strategy: str = "unknown"
    model_versions: Dict[str, str] = None
    
    # Quality metrics
    overall_quality_score: float = 0.0
    recommendation: str = ""
    
    # Error handling
    errors: List[str] = None
    fallback_used: bool = False
    
    def __post_init__(self):
        if self.model_versions is None:
            self.model_versions = {}
        if self.errors is None:
            self.errors = []


class AIModelOrchestrator:
    """
    Central orchestrator for AI model coordination and workflow management
    
    This class manages the dual-model architecture, routing requests between
    detection and explanation models based on performance requirements and
    availability.
    """
    
    def __init__(
        self,
        detection_model_path: str = "./Llama-Phishsense-1B",
        explanation_model_path: str = "./Llama-3.2-1B-Pure",
        device: Optional[str] = None,
        enable_async: bool = True
    ):
        """
        Initialize the AI model orchestrator
        
        Args:
            detection_model_path: Path to detection model
            explanation_model_path: Path to explanation model
            device: Target device for models
            enable_async: Whether to enable asynchronous processing
        """
        self.detection_model_path = detection_model_path
        self.explanation_model_path = explanation_model_path
        self.device = device or ("cuda" if self._check_cuda() else "cpu")
        self.enable_async = enable_async
        
        # Model instances
        self.detection_model: Optional[LocalPhishingDetector] = None
        self.explanation_model: Optional[ChainOfThoughtGenerator] = None
        
        # State tracking
        self.is_initialized = False
        self.detection_loaded = False
        self.explanation_loaded = False
        
        # Performance monitoring system
        self.performance_monitor = get_performance_monitor()
        
        # Legacy performance stats (for backward compatibility)
        self.performance_stats = {
            "total_requests": 0,
            "successful_detections": 0,
            "successful_explanations": 0,
            "average_detection_time": 0.0,
            "average_explanation_time": 0.0,
            "error_count": 0
        }
        
        logger.info(f"AIModelOrchestrator initialized - Device: {self.device}")
    
    def _check_cuda(self) -> bool:
        """Check if CUDA is available"""
        try:
            import torch
            return torch.cuda.is_available()
        except ImportError:
            return False
    
    async def initialize(self, load_detection: bool = True, load_explanation: bool = True) -> bool:
        """
        Initialize the orchestrator and load models
        
        Args:
            load_detection: Whether to load the detection model
            load_explanation: Whether to load the explanation model
            
        Returns:
            bool: True if initialization successful
        """
        try:
            logger.info("🚀 Initializing AI Model Orchestrator...")
            
            # Initialize models based on requirements
            if load_detection:
                await self._initialize_detection_model()
            
            if load_explanation:
                await self._initialize_explanation_model()
            
            # Check if at least one model is loaded
            if not (self.detection_loaded or self.explanation_loaded):
                logger.error("❌ No models loaded successfully")
                return False
            
            self.is_initialized = True
            
            # Log initialization status
            status_msg = "✅ Orchestrator initialized successfully\n"
            status_msg += f"   🔍 Detection Model: {'✅ Loaded' if self.detection_loaded else '❌ Not loaded'}\n"
            status_msg += f"   🧠 Explanation Model: {'✅ Loaded' if self.explanation_loaded else '❌ Not loaded'}\n"
            status_msg += f"   🖥️ Device: {self.device}\n"
            status_msg += f"   ⚡ Async Mode: {'Enabled' if self.enable_async else 'Disabled'}"
            
            logger.info(status_msg)
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize orchestrator: {str(e)}")
            return False
    
    async def _initialize_detection_model(self):
        """Initialize the detection model"""
        try:
            logger.info("🔍 Loading detection model...")
            self.detection_model = create_local_detector(
                model_path=self.detection_model_path,
                device=self.device,
                auto_load=True
            )
            self.detection_loaded = self.detection_model.is_loaded
            
            if self.detection_loaded:
                logger.info("✅ Detection model loaded successfully")
            else:
                logger.warning("⚠️ Detection model failed to load")
                
        except Exception as e:
            logger.error(f"❌ Detection model initialization failed: {str(e)}")
            self.detection_loaded = False
    
    async def _initialize_explanation_model(self):
        """Initialize the explanation model"""
        try:
            logger.info("🧠 Loading explanation model...")
            self.explanation_model = create_cot_generator(
                model_path=self.explanation_model_path,
                device=self.device,
                auto_load=True
            )
            self.explanation_loaded = self.explanation_model.is_loaded
            
            if self.explanation_loaded:
                logger.info("✅ Explanation model loaded successfully")
            else:
                logger.warning("⚠️ Explanation model failed to load")
                
        except Exception as e:
            logger.error(f"❌ Explanation model initialization failed: {str(e)}")
            self.explanation_loaded = False
    
    async def analyze_email(
        self,
        email_text: str,
        strategy: ProcessingStrategy = ProcessingStrategy.HYBRID,
        include_explanation: bool = True,
        explanation_type: str = "detailed"
    ) -> OrchestrationResult:
        """
        Perform complete email analysis using the orchestrated model pipeline
        
        Args:
            email_text: Email content to analyze
            strategy: Processing strategy to use
            include_explanation: Whether to generate explanations
            explanation_type: Type of explanation ("detailed", "concise", "structured")
            
        Returns:
            OrchestrationResult: Complete analysis results
        """
        if not self.is_initialized:
            raise RuntimeError("Orchestrator not initialized. Call initialize() first.")
        
        start_time = time.time()
        self.performance_stats["total_requests"] += 1
        
        logger.info(f"📧 Analyzing email with {strategy.value} strategy...")
        
        try:
            if strategy == ProcessingStrategy.HYBRID:
                return await self._process_hybrid(email_text, include_explanation, explanation_type)
            elif strategy == ProcessingStrategy.SEQUENTIAL:
                return await self._process_sequential(email_text, include_explanation, explanation_type)
            elif strategy == ProcessingStrategy.DETECTION_ONLY:
                return await self._process_detection_only(email_text)
            elif strategy == ProcessingStrategy.EXPLANATION_ONLY:
                return await self._process_explanation_only(email_text, True)  # Assume phishing for explanation-only
            else:
                return await self._process_fallback(email_text)
                
        except Exception as e:
            self.performance_stats["error_count"] += 1
            logger.error(f"❌ Analysis failed: {str(e)}")
            
            # Return error result
            return OrchestrationResult(
                is_phishing=False,  # Conservative default
                confidence=0.0,
                total_processing_time=time.time() - start_time,
                processing_strategy=strategy.value,
                errors=[str(e)],
                fallback_used=True,
                recommendation="Analysis failed - manual review recommended"
            )
    
    async def _process_hybrid(
        self,
        email_text: str,
        include_explanation: bool,
        explanation_type: str
    ) -> OrchestrationResult:
        """
        Process using hybrid strategy (optimized dual-model)
        """
        start_time = time.time()
        
        # Step 1: Detection
        detection_result = None
        if self.detection_loaded:
            try:
                detection_start = time.time()
                detection_result = self.detection_model.predict(email_text)
                detection_time = time.time() - detection_start
                
                # Record performance metrics
                self.performance_monitor.record_detection_metrics(
                    processing_time=detection_time,
                    prediction=detection_result.is_phishing,
                    confidence=detection_result.confidence
                )
                
                self.performance_stats["successful_detections"] += 1
                self._update_average_time("detection", detection_time)
                
                logger.info(f"🔍 Detection: {'🚨 PHISHING' if detection_result.is_phishing else '✅ LEGITIMATE'} (confidence: {detection_result.confidence:.2f})")
                
            except Exception as e:
                # Record error metrics
                self.performance_monitor.record_detection_metrics(
                    processing_time=time.time() - detection_start if 'detection_start' in locals() else 0.0,
                    prediction=False,
                    confidence=0.0,
                    error=str(e)
                )
                logger.error(f"Detection failed: {str(e)}")
                detection_result = None
        
        # Step 2: Explanation (if requested and detection succeeded)
        explanation_result = None
        if include_explanation and detection_result and self.explanation_loaded:
            try:
                explanation_start = time.time()
                explanation_result = self.explanation_model.generate_explanation(
                    email_text,
                    detection_result.is_phishing,
                    explanation_type
                )
                explanation_time = time.time() - explanation_start
                
                # Record performance metrics
                self.performance_monitor.record_explanation_metrics(
                    processing_time=explanation_time,
                    token_count=explanation_result.tokens_used,
                    quality_score=explanation_result.confidence
                )
                
                self.performance_stats["successful_explanations"] += 1
                self._update_average_time("explanation", explanation_time)
                
                logger.info(f"🧠 Explanation generated (quality: {explanation_result.confidence:.2f})")
                
            except Exception as e:
                # Record error metrics
                self.performance_monitor.record_explanation_metrics(
                    processing_time=time.time() - explanation_start if 'explanation_start' in locals() else 0.0,
                    token_count=0,
                    quality_score=0.0,
                    error=str(e)
                )
                logger.error(f"Explanation generation failed: {str(e)}")
                explanation_result = None
        
        # Aggregate results
        total_time = time.time() - start_time
        
        # Determine final result
        is_phishing = detection_result.is_phishing if detection_result else False
        confidence = detection_result.confidence if detection_result else 0.0
        
        # Calculate overall quality
        quality_score = self._calculate_quality_score(detection_result, explanation_result)
        
        # Generate recommendation
        recommendation = self._generate_recommendation(detection_result, explanation_result)
        
        return OrchestrationResult(
            is_phishing=is_phishing,
            confidence=confidence,
            detection_result=detection_result,
            explanation_result=explanation_result,
            total_processing_time=total_time,
            processing_strategy="hybrid",
            model_versions={
                "detection": detection_result.model_version if detection_result else "none",
                "explanation": explanation_result.model_version if explanation_result else "none"
            },
            overall_quality_score=quality_score,
            recommendation=recommendation
        )
    
    async def _process_sequential(
        self,
        email_text: str,
        include_explanation: bool,
        explanation_type: str
    ) -> OrchestrationResult:
        """
        Process using sequential strategy (detection first, then explanation)
        """
        # For now, sequential is the same as hybrid
        # In future versions, this could implement different timing strategies
        return await self._process_hybrid(email_text, include_explanation, explanation_type)
    
    async def _process_detection_only(self, email_text: str) -> OrchestrationResult:
        """
        Process using detection-only strategy
        """
        if not self.detection_loaded:
            raise RuntimeError("Detection model not available for detection-only processing")
        
        start_time = time.time()
        detection_result = self.detection_model.predict(email_text)
        total_time = time.time() - start_time
        
        return OrchestrationResult(
            is_phishing=detection_result.is_phishing,
            confidence=detection_result.confidence,
            detection_result=detection_result,
            total_processing_time=total_time,
            processing_strategy="detection_only",
            model_versions={"detection": detection_result.model_version},
            overall_quality_score=detection_result.confidence,
            recommendation="Detection completed - no explanation generated"
        )
    
    async def _process_explanation_only(self, email_text: str, assume_phishing: bool) -> OrchestrationResult:
        """
        Process using explanation-only strategy
        """
        if not self.explanation_loaded:
            raise RuntimeError("Explanation model not available for explanation-only processing")
        
        start_time = time.time()
        explanation_result = self.explanation_model.generate_explanation(
            email_text,
            assume_phishing,
            "detailed"
        )
        total_time = time.time() - start_time
        
        return OrchestrationResult(
            is_phishing=assume_phishing,
            confidence=explanation_result.confidence,
            explanation_result=explanation_result,
            total_processing_time=total_time,
            processing_strategy="explanation_only",
            model_versions={"explanation": explanation_result.model_version},
            overall_quality_score=explanation_result.confidence,
            recommendation="Explanation generated without detection"
        )
    
    async def _process_fallback(self, email_text: str) -> OrchestrationResult:
        """
        Process using fallback strategy (basic rule-based)
        """
        start_time = time.time()
        
        # Simple keyword-based fallback
        phishing_keywords = ["urgent", "suspended", "verify", "click here", "prize", "winner", "expired"]
        
        is_phishing = any(keyword.lower() in email_text.lower() for keyword in phishing_keywords)
        confidence = 0.3  # Low confidence for rule-based detection
        
        total_time = time.time() - start_time
        
        return OrchestrationResult(
            is_phishing=is_phishing,
            confidence=confidence,
            total_processing_time=total_time,
            processing_strategy="fallback",
            model_versions={"fallback": "rule-based-v1"},
            overall_quality_score=0.3,
            recommendation="Fallback analysis used - manual review strongly recommended",
            fallback_used=True
        )
    
    def _calculate_quality_score(
        self,
        detection_result: Optional[DetectionResult],
        explanation_result: Optional[ExplanationResult]
    ) -> float:
        """
        Calculate overall analysis quality score
        """
        score = 0.0
        
        if detection_result:
            score += detection_result.confidence * 0.6  # Detection weight: 60%
        
        if explanation_result:
            score += explanation_result.confidence * 0.4  # Explanation weight: 40%
        
        return min(score, 1.0)
    
    def _generate_recommendation(
        self,
        detection_result: Optional[DetectionResult],
        explanation_result: Optional[ExplanationResult]
    ) -> str:
        """
        Generate actionable recommendation based on results
        """
        if not detection_result:
            return "Analysis incomplete - manual review required"
        
        if detection_result.is_phishing:
            if detection_result.confidence > 0.8:
                return "HIGH RISK: Block email and alert user immediately"
            elif detection_result.confidence > 0.6:
                return "MEDIUM RISK: Quarantine for manual review"
            else:
                return "LOW-MEDIUM RISK: Flag for additional analysis"
        else:
            if detection_result.confidence > 0.8:
                return "LEGITIMATE: Allow delivery with standard monitoring"
            else:
                return "UNCERTAIN: Additional verification recommended"
    
    def _update_average_time(self, operation: str, new_time: float):
        """Update running average for operation time"""
        key = f"average_{operation}_time"
        current_avg = self.performance_stats[key]
        count_key = f"successful_{operation}s"
        count = self.performance_stats[count_key]
        
        # Calculate new average
        self.performance_stats[key] = ((current_avg * (count - 1)) + new_time) / count
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """
        Get current performance statistics
        """
        return {
            **self.performance_stats,
            "detection_model_loaded": self.detection_loaded,
            "explanation_model_loaded": self.explanation_loaded,
            "device": self.device,
            "success_rate": (
                (self.performance_stats["successful_detections"] + 
                 self.performance_stats["successful_explanations"]) /
                max(self.performance_stats["total_requests"] * 2, 1)
            ) if self.performance_stats["total_requests"] > 0 else 0.0
        }
    
    def get_system_status(self) -> Dict[str, Any]:
        """
        Get comprehensive system status
        """
        return {
            "orchestrator_initialized": self.is_initialized,
            "models": {
                "detection": {
                    "loaded": self.detection_loaded,
                    "path": self.detection_model_path,
                    "info": self.detection_model.get_model_info() if self.detection_loaded else None
                },
                "explanation": {
                    "loaded": self.explanation_loaded,
                    "path": self.explanation_model_path,
                    "info": self.explanation_model.get_model_info() if self.explanation_loaded else None
                }
            },
            "performance": self.get_performance_stats(),
            "device": self.device,
            "async_enabled": self.enable_async
        }
    
    async def shutdown(self):
        """
        Gracefully shutdown the orchestrator and unload models
        """
        logger.info("🔄 Shutting down AI Model Orchestrator...")
        
        try:
            if self.detection_model and self.detection_loaded:
                self.detection_model.unload_model()
                logger.info("✅ Detection model unloaded")
            
            if self.explanation_model and self.explanation_loaded:
                self.explanation_model.unload_model()
                logger.info("✅ Explanation model unloaded")
            
            self.is_initialized = False
            self.detection_loaded = False
            self.explanation_loaded = False
            
            logger.info("✅ Orchestrator shutdown complete")
            
        except Exception as e:
            logger.error(f"❌ Error during shutdown: {str(e)}")


# Factory function for easy instantiation
async def create_orchestrator(
    detection_model_path: str = "./Llama-Phishsense-1B",
    explanation_model_path: str = "./Llama-3.2-1B-Pure",
    device: Optional[str] = None,
    auto_initialize: bool = True
) -> AIModelOrchestrator:
    """
    Factory function to create and optionally initialize an orchestrator
    
    Args:
        detection_model_path: Path to detection model
        explanation_model_path: Path to explanation model
        device: Target device
        auto_initialize: Whether to automatically initialize
        
    Returns:
        AIModelOrchestrator instance
    """
    orchestrator = AIModelOrchestrator(
        detection_model_path=detection_model_path,
        explanation_model_path=explanation_model_path,
        device=device
    )
    
    if auto_initialize:
        success = await orchestrator.initialize()
        if not success:
            logger.warning("Failed to auto-initialize orchestrator during creation")
    
    return orchestrator


# Synchronous wrapper for non-async contexts
def create_orchestrator_sync(
    detection_model_path: str = "./Llama-Phishsense-1B",
    explanation_model_path: str = "./Llama-3.2-1B-Pure",
    device: Optional[str] = None,
    auto_initialize: bool = True
) -> AIModelOrchestrator:
    """
    Synchronous wrapper for orchestrator creation
    """
    try:
        # Check if we're already in an event loop
        loop = asyncio.get_running_loop()
        # If we're in a running loop, create without auto-initialization
        # and let the caller handle async initialization
        orchestrator = AIModelOrchestrator(
            detection_model_path=detection_model_path,
            explanation_model_path=explanation_model_path,
            device=device
        )
        # Don't auto-initialize when called from async context
        return orchestrator
    except RuntimeError:
        # No running event loop, safe to use asyncio.run()
        return asyncio.run(create_orchestrator(
            detection_model_path=detection_model_path,
            explanation_model_path=explanation_model_path,
            device=device,
            auto_initialize=auto_initialize
        ))


if __name__ == "__main__":
    # Example usage
    async def main():
        print("🎯 AI Model Orchestrator Test")
        print("=" * 60)
        
        # Create orchestrator
        orchestrator = await create_orchestrator()
        
        if orchestrator.is_initialized:
            # Test email analysis
            test_emails = [
                "URGENT: Your account will be suspended! Click here immediately to verify: http://fake-bank.com/verify",
                "Dear colleague, please find the meeting notes attached. Best regards, John from HR."
            ]
            
            for i, email in enumerate(test_emails, 1):
                print(f"\n📧 Test Email {i}: {email[:50]}...")
                
                # Analyze with hybrid strategy
                result = await orchestrator.analyze_email(
                    email,
                    strategy=ProcessingStrategy.HYBRID,
                    include_explanation=True
                )
                
                print(f"🎯 Result: {'🚨 PHISHING' if result.is_phishing else '✅ LEGITIMATE'}")
                print(f"📊 Confidence: {result.confidence:.2f}")
                print(f"⏱️ Processing Time: {result.total_processing_time:.3f}s")
                print(f"🏆 Quality Score: {result.overall_quality_score:.2f}")
                print(f"💡 Recommendation: {result.recommendation}")
            
            # Show performance stats
            print(f"\n📈 Performance Statistics:")
            stats = orchestrator.get_performance_stats()
            for key, value in stats.items():
                print(f"   {key}: {value}")
            
            # Shutdown
            await orchestrator.shutdown()
        else:
            print("❌ Failed to initialize orchestrator for testing")
    
    # Run the async main function
    asyncio.run(main()) 