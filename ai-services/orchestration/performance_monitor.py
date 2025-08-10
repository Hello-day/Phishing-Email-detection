"""
Performance Monitoring Module

This module provides comprehensive performance monitoring and optimization
tracking for the AI model orchestration system.

Features:
- Real-time performance metrics
- Accuracy tracking and analysis
- Response time monitoring
- Model comparison and optimization insights
"""

import time
import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class PerformanceMetrics:
    """
    Performance metrics data structure
    """
    timestamp: datetime
    model_type: str  # "detection" or "explanation"
    processing_time: float
    accuracy: Optional[float] = None
    confidence: float = 0.0
    token_count: int = 0
    error: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data


@dataclass
class AccuracyMetrics:
    """
    Accuracy tracking data structure
    """
    total_predictions: int = 0
    correct_predictions: int = 0
    false_positives: int = 0
    false_negatives: int = 0
    phishing_detected: int = 0
    legitimate_detected: int = 0
    
    @property
    def accuracy(self) -> float:
        """Calculate overall accuracy"""
        if self.total_predictions == 0:
            return 0.0
        return self.correct_predictions / self.total_predictions
    
    @property
    def precision(self) -> float:
        """Calculate precision (TP / (TP + FP))"""
        if (self.phishing_detected + self.false_positives) == 0:
            return 0.0
        return self.phishing_detected / (self.phishing_detected + self.false_positives)
    
    @property
    def recall(self) -> float:
        """Calculate recall (TP / (TP + FN))"""
        if (self.phishing_detected + self.false_negatives) == 0:
            return 0.0
        return self.phishing_detected / (self.phishing_detected + self.false_negatives)
    
    @property
    def f1_score(self) -> float:
        """Calculate F1 score"""
        p = self.precision
        r = self.recall
        if (p + r) == 0:
            return 0.0
        return 2 * (p * r) / (p + r)


class PerformanceMonitor:
    """
    Comprehensive performance monitoring and optimization tracking
    """
    
    def __init__(self, max_history: int = 1000):
        """
        Initialize performance monitor
        
        Args:
            max_history: Maximum number of metrics to keep in memory
        """
        self.max_history = max_history
        self.metrics_history: List[PerformanceMetrics] = []
        self.accuracy_tracker = AccuracyMetrics()
        
        # Performance baselines
        self.baselines = {
            "detection_accuracy": 0.97,  # Paper benchmark
            "detection_response_time": 1.0,  # Target 1 second
            "explanation_response_time": 5.0,  # Target 5 seconds
            "explanation_quality": 0.8  # Target quality score
        }
        
        logger.info("PerformanceMonitor initialized")
    
    def record_detection_metrics(
        self,
        processing_time: float,
        prediction: bool,
        actual: Optional[bool] = None,
        confidence: float = 0.0,
        error: Optional[str] = None
    ) -> None:
        """
        Record detection model performance metrics
        
        Args:
            processing_time: Time taken for detection
            prediction: Model prediction (True=phishing, False=legitimate)
            actual: Actual ground truth (if available)
            confidence: Model confidence score
            error: Error message if any
        """
        # Record performance metric
        metric = PerformanceMetrics(
            timestamp=datetime.now(),
            model_type="detection",
            processing_time=processing_time,
            confidence=confidence,
            error=error
        )
        
        # Update accuracy if ground truth is available
        if actual is not None:
            is_correct = (prediction == actual)
            metric.accuracy = 1.0 if is_correct else 0.0
            
            # Update accuracy tracker
            self.accuracy_tracker.total_predictions += 1
            if is_correct:
                self.accuracy_tracker.correct_predictions += 1
            
            if prediction and actual:  # True positive
                self.accuracy_tracker.phishing_detected += 1
            elif prediction and not actual:  # False positive
                self.accuracy_tracker.false_positives += 1
            elif not prediction and actual:  # False negative
                self.accuracy_tracker.false_negatives += 1
            elif not prediction and not actual:  # True negative
                self.accuracy_tracker.legitimate_detected += 1
        
        self._add_metric(metric)
        
        # Log performance issues
        if processing_time > self.baselines["detection_response_time"]:
            logger.warning(f"Detection response time exceeded baseline: {processing_time:.2f}s > {self.baselines['detection_response_time']}s")
        
        if error:
            logger.error(f"Detection error recorded: {error}")
    
    def record_explanation_metrics(
        self,
        processing_time: float,
        token_count: int,
        quality_score: float = 0.0,
        error: Optional[str] = None
    ) -> None:
        """
        Record explanation model performance metrics
        
        Args:
            processing_time: Time taken for explanation generation
            token_count: Number of tokens generated
            quality_score: Quality assessment score
            error: Error message if any
        """
        metric = PerformanceMetrics(
            timestamp=datetime.now(),
            model_type="explanation",
            processing_time=processing_time,
            confidence=quality_score,
            token_count=token_count,
            error=error
        )
        
        self._add_metric(metric)
        
        # Log performance issues
        if processing_time > self.baselines["explanation_response_time"]:
            logger.warning(f"Explanation response time exceeded baseline: {processing_time:.2f}s > {self.baselines['explanation_response_time']}s")
        
        if quality_score < self.baselines["explanation_quality"]:
            logger.warning(f"Explanation quality below baseline: {quality_score:.2f} < {self.baselines['explanation_quality']}")
        
        if error:
            logger.error(f"Explanation error recorded: {error}")
    
    def _add_metric(self, metric: PerformanceMetrics) -> None:
        """Add metric to history with size limit"""
        self.metrics_history.append(metric)
        
        # Maintain history size limit
        if len(self.metrics_history) > self.max_history:
            self.metrics_history.pop(0)
    
    def get_performance_summary(self, hours: int = 24) -> Dict[str, Any]:
        """
        Get performance summary for the specified time period
        
        Args:
            hours: Number of hours to look back
            
        Returns:
            Dict containing performance summary
        """
        cutoff_time = datetime.now() - timedelta(hours=hours)
        recent_metrics = [m for m in self.metrics_history if m.timestamp >= cutoff_time]
        
        if not recent_metrics:
            return {"message": "No metrics available for the specified period"}
        
        # Separate detection and explanation metrics
        detection_metrics = [m for m in recent_metrics if m.model_type == "detection"]
        explanation_metrics = [m for m in recent_metrics if m.model_type == "explanation"]
        
        summary = {
            "time_period": f"Last {hours} hours",
            "total_requests": len(recent_metrics),
            "detection": self._analyze_detection_metrics(detection_metrics),
            "explanation": self._analyze_explanation_metrics(explanation_metrics),
            "accuracy": asdict(self.accuracy_tracker),
            "baseline_comparison": self._compare_to_baselines(recent_metrics)
        }
        
        return summary
    
    def _analyze_detection_metrics(self, metrics: List[PerformanceMetrics]) -> Dict[str, Any]:
        """Analyze detection model metrics"""
        if not metrics:
            return {"message": "No detection metrics available"}
        
        processing_times = [m.processing_time for m in metrics if m.error is None]
        confidences = [m.confidence for m in metrics if m.error is None]
        error_count = len([m for m in metrics if m.error is not None])
        
        return {
            "total_requests": len(metrics),
            "successful_requests": len(processing_times),
            "error_count": error_count,
            "avg_processing_time": sum(processing_times) / len(processing_times) if processing_times else 0,
            "max_processing_time": max(processing_times) if processing_times else 0,
            "min_processing_time": min(processing_times) if processing_times else 0,
            "avg_confidence": sum(confidences) / len(confidences) if confidences else 0,
            "success_rate": len(processing_times) / len(metrics) if metrics else 0
        }
    
    def _analyze_explanation_metrics(self, metrics: List[PerformanceMetrics]) -> Dict[str, Any]:
        """Analyze explanation model metrics"""
        if not metrics:
            return {"message": "No explanation metrics available"}
        
        processing_times = [m.processing_time for m in metrics if m.error is None]
        quality_scores = [m.confidence for m in metrics if m.error is None]
        token_counts = [m.token_count for m in metrics if m.error is None and m.token_count > 0]
        error_count = len([m for m in metrics if m.error is not None])
        
        return {
            "total_requests": len(metrics),
            "successful_requests": len(processing_times),
            "error_count": error_count,
            "avg_processing_time": sum(processing_times) / len(processing_times) if processing_times else 0,
            "max_processing_time": max(processing_times) if processing_times else 0,
            "min_processing_time": min(processing_times) if processing_times else 0,
            "avg_quality_score": sum(quality_scores) / len(quality_scores) if quality_scores else 0,
            "avg_token_count": sum(token_counts) / len(token_counts) if token_counts else 0,
            "success_rate": len(processing_times) / len(metrics) if metrics else 0
        }
    
    def _compare_to_baselines(self, metrics: List[PerformanceMetrics]) -> Dict[str, Any]:
        """Compare current performance to baselines"""
        detection_metrics = [m for m in metrics if m.model_type == "detection" and m.error is None]
        explanation_metrics = [m for m in metrics if m.model_type == "explanation" and m.error is None]
        
        comparison = {}
        
        # Detection baseline comparison
        if detection_metrics:
            avg_detection_time = sum(m.processing_time for m in detection_metrics) / len(detection_metrics)
            comparison["detection_response_time"] = {
                "current": avg_detection_time,
                "baseline": self.baselines["detection_response_time"],
                "meets_baseline": avg_detection_time <= self.baselines["detection_response_time"]
            }
        
        # Explanation baseline comparison
        if explanation_metrics:
            avg_explanation_time = sum(m.processing_time for m in explanation_metrics) / len(explanation_metrics)
            avg_quality = sum(m.confidence for m in explanation_metrics) / len(explanation_metrics)
            
            comparison["explanation_response_time"] = {
                "current": avg_explanation_time,
                "baseline": self.baselines["explanation_response_time"],
                "meets_baseline": avg_explanation_time <= self.baselines["explanation_response_time"]
            }
            
            comparison["explanation_quality"] = {
                "current": avg_quality,
                "baseline": self.baselines["explanation_quality"],
                "meets_baseline": avg_quality >= self.baselines["explanation_quality"]
            }
        
        # Accuracy baseline comparison
        comparison["detection_accuracy"] = {
            "current": self.accuracy_tracker.accuracy,
            "baseline": self.baselines["detection_accuracy"],
            "meets_baseline": self.accuracy_tracker.accuracy >= self.baselines["detection_accuracy"]
        }
        
        return comparison
    
    def get_optimization_recommendations(self) -> List[str]:
        """
        Generate optimization recommendations based on performance data
        
        Returns:
            List of optimization recommendations
        """
        recommendations = []
        summary = self.get_performance_summary(hours=24)
        
        # Check detection performance
        if "detection" in summary and summary["detection"].get("avg_processing_time", 0) > self.baselines["detection_response_time"]:
            recommendations.append("Consider optimizing detection model parameters or using model quantization for faster inference")
        
        # Check explanation performance
        if "explanation" in summary and summary["explanation"].get("avg_processing_time", 0) > self.baselines["explanation_response_time"]:
            recommendations.append("Reduce explanation model max_new_tokens or implement response caching")
        
        # Check accuracy
        if self.accuracy_tracker.accuracy < self.baselines["detection_accuracy"]:
            recommendations.append("Review detection model prompt engineering or consider fine-tuning")
        
        # Check error rates
        detection_success = summary.get("detection", {}).get("success_rate", 1.0)
        explanation_success = summary.get("explanation", {}).get("success_rate", 1.0)
        
        if detection_success < 0.95:
            recommendations.append("Investigate detection model errors and improve error handling")
        
        if explanation_success < 0.95:
            recommendations.append("Address explanation model safety filters or prompt issues")
        
        if not recommendations:
            recommendations.append("Performance is within acceptable ranges - continue monitoring")
        
        return recommendations
    
    def export_metrics(self, filepath: str) -> bool:
        """
        Export metrics to JSON file
        
        Args:
            filepath: Path to save metrics
            
        Returns:
            bool: True if export successful
        """
        try:
            export_data = {
                "export_timestamp": datetime.now().isoformat(),
                "metrics": [m.to_dict() for m in self.metrics_history],
                "accuracy_tracker": asdict(self.accuracy_tracker),
                "baselines": self.baselines,
                "summary": self.get_performance_summary(hours=24)
            }
            
            with open(filepath, 'w') as f:
                json.dump(export_data, f, indent=2)
            
            logger.info(f"Metrics exported to {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to export metrics: {str(e)}")
            return False
    
    def reset_metrics(self) -> None:
        """Reset all metrics and counters"""
        self.metrics_history.clear()
        self.accuracy_tracker = AccuracyMetrics()
        logger.info("Performance metrics reset")


# Global performance monitor instance
_performance_monitor = None

def get_performance_monitor() -> PerformanceMonitor:
    """Get the global performance monitor instance"""
    global _performance_monitor
    if _performance_monitor is None:
        _performance_monitor = PerformanceMonitor()
    return _performance_monitor


if __name__ == "__main__":
    # Example usage and testing
    print("🔍 Performance Monitor Test")
    print("=" * 50)
    
    monitor = PerformanceMonitor()
    
    # Simulate some metrics
    import random
    
    # Simulate detection metrics
    for i in range(10):
        is_phishing = random.choice([True, False])
        actual = is_phishing  # Perfect accuracy for test
        processing_time = random.uniform(0.5, 2.0)
        confidence = random.uniform(0.7, 0.95)
        
        monitor.record_detection_metrics(
            processing_time=processing_time,
            prediction=is_phishing,
            actual=actual,
            confidence=confidence
        )
    
    # Simulate explanation metrics
    for i in range(5):
        processing_time = random.uniform(2.0, 8.0)
        token_count = random.randint(100, 400)
        quality_score = random.uniform(0.6, 0.95)
        
        monitor.record_explanation_metrics(
            processing_time=processing_time,
            token_count=token_count,
            quality_score=quality_score
        )
    
    # Get performance summary
    summary = monitor.get_performance_summary()
    print("\n📊 Performance Summary:")
    print(json.dumps(summary, indent=2))
    
    # Get optimization recommendations
    recommendations = monitor.get_optimization_recommendations()
    print(f"\n💡 Optimization Recommendations:")
    for i, rec in enumerate(recommendations, 1):
        print(f"   {i}. {rec}")
    
    print("\n✅ Performance monitoring test completed") 