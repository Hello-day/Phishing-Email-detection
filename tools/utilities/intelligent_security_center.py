#!/usr/bin/env python3
"""
Intelligent Security Policy Center - Main Application

This is the main entry point for the AI-driven phishing email detection platform.
It provides a clean, modular interface for email security analysis with 
Chain-of-Thought explanations.

Features:
- Dual-model architecture (Detection + Explanation)
- Professional English interface
- Comprehensive security analysis
- Performance monitoring
- Multiple operation modes
"""

import asyncio
import logging
import time
import sys
import os
from typing import List, Dict, Any

# Add AI services to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'ai-services'))

from orchestration.model_router import (
    AIModelOrchestrator, 
    ProcessingStrategy, 
    OrchestrationResult,
    create_orchestrator_sync
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class IntelligentSecurityCenter:
    """
    Main application class for the Intelligent Security Policy Center
    
    This class provides a high-level interface for the complete phishing detection
    and explanation system, abstracting the complexity of the underlying AI models.
    """
    
    def __init__(
        self,
        detection_model_path: str = "./Llama-Phishsense-1B",
        explanation_model_path: str = "./Llama-3.2-1B-Pure",
        device: str = None
    ):
        """
        Initialize the Intelligent Security Center
        
        Args:
            detection_model_path: Path to Llama-Phishsense-1B model
            explanation_model_path: Path to Llama-3.2-1B-Instruct model
            device: Target device ('cuda', 'cpu', or None for auto-detection)
        """
        self.detection_model_path = detection_model_path
        self.explanation_model_path = explanation_model_path
        self.device = device
        
        # Core orchestrator
        self.orchestrator: AIModelOrchestrator = None
        self.is_ready = False
        
        # Session statistics
        self.session_stats = {
            "emails_analyzed": 0,
            "phishing_detected": 0,
            "legitimate_emails": 0,
            "total_processing_time": 0.0,
            "explanations_generated": 0
        }
        
        logger.info("Intelligent Security Center initialized")
    
    def initialize(self) -> bool:
        """
        Initialize the security center and load AI models
        
        Returns:
            bool: True if initialization successful
        """
        try:
            print("🚀 Initializing Intelligent Security Policy Center...")
            print("=" * 70)
            
            # Create orchestrator
            self.orchestrator = create_orchestrator_sync(
                detection_model_path=self.detection_model_path,
                explanation_model_path=self.explanation_model_path,
                device=self.device,
                auto_initialize=True
            )
            
            if not self.orchestrator.is_initialized:
                print("❌ Failed to initialize AI models")
                return False
            
            self.is_ready = True
            
            # Display initialization status
            self._display_system_status()
            
            print("✅ Security Center ready for email analysis")
            print("=" * 70)
            
            return True
            
        except Exception as e:
            print(f"❌ Initialization failed: {str(e)}")
            logger.error(f"Initialization error: {str(e)}")
            return False
    
    def analyze_email(
        self,
        email_content: str,
        include_explanation: bool = True,
        explanation_type: str = "detailed"
    ) -> Dict[str, Any]:
        """
        Analyze an email for phishing threats with optional explanation
        
        Args:
            email_content: Email text to analyze
            include_explanation: Whether to generate explanations
            explanation_type: Type of explanation ("detailed", "concise", "structured")
            
        Returns:
            Dict containing analysis results
        """
        if not self.is_ready:
            raise RuntimeError("Security Center not initialized. Call initialize() first.")
        
        try:
            # Perform analysis using orchestrator
            result = asyncio.run(
                self.orchestrator.analyze_email(
                    email_content,
                    strategy=ProcessingStrategy.HYBRID,
                    include_explanation=include_explanation,
                    explanation_type=explanation_type
                )
            )
            
            # Update session statistics
            self._update_session_stats(result)
            
            # Format result for return
            return self._format_analysis_result(result)
            
        except Exception as e:
            logger.error(f"Email analysis failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "recommendation": "Manual review required due to analysis failure"
            }
    
    def quick_test(self) -> None:
        """
        Run quick test with predefined email samples
        """
        if not self.is_ready:
            print("❌ Security Center not initialized")
            return
        
        print("\n🎯 Quick Test Mode - Dual Model Demonstration")
        print("=" * 70)
        
        # Diverse test sample set
        test_samples = [
            {
                "content": "URGENT: Your account will be suspended! Click here immediately to verify: http://fake-bank.com/verify",
                "type": "Phishing Email",
                "category": "Account Threat"
            },
            {
                "content": "Congratulations! You've won $1,000,000 in our exclusive lottery! Click to claim your prize now: http://scam-lottery.win/claim?id=12345",
                "type": "Phishing Email",
                "category": "Fake Prize"
            },
            {
                "content": "Your PayPal payment of $299.99 has been processed. If this wasn't you, please verify your account immediately: http://fake-paypal-security.com",
                "type": "Phishing Email",
                "category": "Payment Scam"
            },
            {
                "content": "IT Security Alert: Your password will expire in 2 hours. Update it now to prevent account lockout: http://company-fake-login.net/update",
                "type": "Phishing Email",
                "category": "IT Support Scam"
            },
            {
                "content": "Dear colleague, please find the meeting notes attached. Best regards, John from HR.",
                "type": "Legitimate Email",
                "category": "Work Communication"
            },
            {
                "content": "Thank you for your order #ORD-2024-12345. Your items will be shipped within 2-3 business days. Track your order at our customer portal.",
                "type": "Legitimate Email",
                "category": "Order Confirmation"
            }
        ]
        
        print(f"📊 Test Sample Count: {len(test_samples)}")
        print(f"🎯 Coverage: Account threats, fake prizes, payment scams, work communications, order confirmations")
        
        correct_predictions = 0
        total_samples = len(test_samples)
        
        for i, sample in enumerate(test_samples, 1):
            print(f"\n📧 Test Email {i}/{total_samples}: {sample['type']} ({sample['category']})")
            print(f"📄 Content: {sample['content'][:80]}{'...' if len(sample['content']) > 80 else ''}")
            print("-" * 50)
            
            # Analyze email
            start_time = time.time()
            result = self.analyze_email(sample['content'], include_explanation=True)
            analysis_time = time.time() - start_time
            
            if result.get('success', False):
                # Check accuracy
                expected_phishing = sample['type'] == "Phishing Email"
                predicted_phishing = result['is_phishing']
                is_correct = expected_phishing == predicted_phishing
                
                if is_correct:
                    correct_predictions += 1
                
                # Display results
                status_icon = "🚨" if result['is_phishing'] else "✅"
                accuracy_icon = "✅" if is_correct else "❌"
                
                print(f"🔍 Detection: {status_icon} {result['threat_level']} {accuracy_icon}")
                print(f"📊 Confidence: {result['confidence']:.2f}")
                print(f"⏱️ Processing Time: {analysis_time:.3f}s")
                print(f"🎯 Expected: {sample['type']}")
                
                # Show explanation for first few samples
                if i <= 4 or not is_correct:
                    if result.get('explanation'):
                        print(f"\n🧠 AI Security Analysis:")
                        print("📊" + "-" * 48)
                        print(result['explanation'])
                        print("📊" + "-" * 48)
                    else:
                        print("💡 (Explanation not available)")
                else:
                    print("💡 (Explanation omitted for brevity - available in interactive mode)")
            else:
                print(f"❌ Analysis failed: {result.get('error', 'Unknown error')}")
        
        # Display test results
        accuracy = (correct_predictions / total_samples) * 100
        print(f"\n" + "=" * 70)
        print(f"📈 Quick Test Results")
        print("=" * 70)
        print(f"✅ Correct Predictions: {correct_predictions}/{total_samples}")
        print(f"📊 Accuracy: {accuracy:.1f}%")
        print(f"📄 Paper Benchmark: 97.0%")
        
        if accuracy >= 95:
            print("🎉 Excellent performance - matches research paper standards!")
        elif accuracy >= 85:
            print("👍 Good performance - system working well")
        elif accuracy >= 75:
            print("⚠️ Moderate performance - may need optimization")
        else:
            print("❌ Poor performance - requires investigation")
        
        print("=" * 70)
    
    def interactive_mode(self) -> None:
        """
        Interactive mode for manual email analysis
        """
        if not self.is_ready:
            print("❌ Security Center not initialized")
            return
        
        print("\n🎮 Interactive Security Analysis Mode")
        print("=" * 70)
        print("💡 Enter email content for analysis. Type 'quit' to exit.")
        
        while True:
            print("\n" + "-" * 50)
            user_input = input("📧 Enter email content: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("👋 Exiting interactive mode")
                break
            
            if not user_input:
                print("⚠️ Email content cannot be empty")
                continue
            
            print(f"\n🔍 Analyzing email...")
            print("=" * 50)
            
            # Analyze email
            result = self.analyze_email(user_input, include_explanation=True)
            
            if result.get('success', False):
                # Display results
                status_icon = "🚨" if result['is_phishing'] else "✅"
                print(f"📊 Detection Result: {status_icon} {result['threat_level']}")
                print(f"🎯 Risk Level: {result['risk_level']}")
                print(f"📈 Confidence: {result['confidence']:.2f}")
                print(f"💡 Recommendation: {result['recommendation']}")
                
                # Ask for explanation
                if result.get('explanation'):
                    show_explanation = input(f"\n🤔 View detailed security analysis? [y/N]: ").strip().lower()
                    if show_explanation in ['y', 'yes']:
                        print(f"\n🧠 AI Security Analysis:")
                        print("-" * 50)
                        print(result['explanation'])
                        print("-" * 50)
            else:
                print(f"❌ Analysis failed: {result.get('error', 'Unknown error')}")
    
    def get_session_statistics(self) -> Dict[str, Any]:
        """
        Get current session statistics
        
        Returns:
            Dict containing session statistics
        """
        if self.orchestrator:
            orchestrator_stats = self.orchestrator.get_performance_stats()
            
            return {
                **self.session_stats,
                "orchestrator_stats": orchestrator_stats,
                "average_processing_time": (
                    self.session_stats["total_processing_time"] / 
                    max(self.session_stats["emails_analyzed"], 1)
                )
            }
        
        return self.session_stats
    
    def show_performance_analysis(self) -> None:
        """
        Display comprehensive performance analysis and optimization recommendations
        """
        if not self.orchestrator:
            print("❌ Orchestrator not available")
            return
        
        print("\n🔍 Performance Analysis & Optimization Center")
        print("=" * 70)
        
        try:
            # Get performance monitor from orchestrator
            performance_monitor = self.orchestrator.performance_monitor
            
            # Get performance summary
            summary = performance_monitor.get_performance_summary(hours=24)
            
            print("📊 24-Hour Performance Summary:")
            print("-" * 50)
            
            if "message" in summary:
                print(f"   {summary['message']}")
            else:
                print(f"   Total Requests: {summary.get('total_requests', 0)}")
                
                # Detection performance
                if "detection" in summary:
                    det = summary["detection"]
                    if "message" not in det:
                        print(f"\n🔍 Detection Model Performance:")
                        print(f"   ✅ Success Rate: {det.get('success_rate', 0):.1%}")
                        print(f"   ⏱️ Avg Response Time: {det.get('avg_processing_time', 0):.2f}s")
                        print(f"   🎯 Avg Confidence: {det.get('avg_confidence', 0):.2f}")
                        print(f"   ❌ Error Count: {det.get('error_count', 0)}")
                
                # Explanation performance
                if "explanation" in summary:
                    exp = summary["explanation"]
                    if "message" not in exp:
                        print(f"\n🧠 Explanation Model Performance:")
                        print(f"   ✅ Success Rate: {exp.get('success_rate', 0):.1%}")
                        print(f"   ⏱️ Avg Response Time: {exp.get('avg_processing_time', 0):.2f}s")
                        print(f"   📊 Avg Quality Score: {exp.get('avg_quality_score', 0):.2f}")
                        print(f"   📝 Avg Token Count: {exp.get('avg_token_count', 0):.0f}")
                        print(f"   ❌ Error Count: {exp.get('error_count', 0)}")
                
                # Accuracy metrics
                if "accuracy" in summary:
                    acc = summary["accuracy"]
                    print(f"\n🎯 Accuracy Metrics:")
                    print(f"   📈 Overall Accuracy: {acc.get('accuracy', 0):.1%}")
                    print(f"   🎪 Precision: {acc.get('precision', 0):.1%}")
                    print(f"   🔍 Recall: {acc.get('recall', 0):.1%}")
                    print(f"   ⚖️ F1 Score: {acc.get('f1_score', 0):.1%}")
                    print(f"   📊 Total Predictions: {acc.get('total_predictions', 0)}")
                
                # Baseline comparison
                if "baseline_comparison" in summary:
                    print(f"\n📏 Baseline Comparison:")
                    baseline = summary["baseline_comparison"]
                    
                    for metric, data in baseline.items():
                        if isinstance(data, dict):
                            status = "✅" if data.get("meets_baseline", False) else "⚠️"
                            print(f"   {status} {metric.replace('_', ' ').title()}: {data.get('current', 0):.2f} (baseline: {data.get('baseline', 0):.2f})")
            
            # Get optimization recommendations
            print(f"\n💡 Optimization Recommendations:")
            print("-" * 50)
            recommendations = performance_monitor.get_optimization_recommendations()
            
            for i, rec in enumerate(recommendations, 1):
                print(f"   {i}. {rec}")
            
            # Performance export option
            print(f"\n💾 Export Options:")
            print("-" * 50)
            export_choice = input("Export performance data to file? (y/N): ").strip().lower()
            
            if export_choice in ['y', 'yes']:
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                filename = f"performance_report_{timestamp}.json"
                
                if performance_monitor.export_metrics(filename):
                    print(f"✅ Performance data exported to: {filename}")
                else:
                    print(f"❌ Failed to export performance data")
            
        except Exception as e:
            print(f"❌ Performance analysis failed: {str(e)}")
            logger.error(f"Performance analysis error: {str(e)}")
        
        print("=" * 70)
        input("\n🔴 Press Enter to return to main menu...")
    
    def _display_system_status(self) -> None:
        """Display system initialization status"""
        if not self.orchestrator:
            return
        
        status = self.orchestrator.get_system_status()
        
        print(f"🏗️ System Architecture Status:")
        print(f"   🔍 Detection Model: {'✅ Loaded' if status['models']['detection']['loaded'] else '❌ Failed'}")
        if status['models']['detection']['loaded']:
            print(f"      Model: Llama-Phishsense-1B (LoRA)")
            print(f"      Base: Llama-Guard-3-1B")
        
        print(f"   🧠 Explanation Model: {'✅ Loaded' if status['models']['explanation']['loaded'] else '❌ Failed'}")
        if status['models']['explanation']['loaded']:
            print(f"      Model: Llama-3.2-1B-Instruct")
            print(f"      Purpose: Chain-of-Thought Analysis")
        
        print(f"   🖥️ Device: {status['device']}")
        print(f"   ⚡ Async Processing: {'Enabled' if status['async_enabled'] else 'Disabled'}")
    
    def _update_session_stats(self, result: OrchestrationResult) -> None:
        """Update session statistics with analysis result"""
        self.session_stats["emails_analyzed"] += 1
        self.session_stats["total_processing_time"] += result.total_processing_time
        
        if result.is_phishing:
            self.session_stats["phishing_detected"] += 1
        else:
            self.session_stats["legitimate_emails"] += 1
        
        if result.explanation_result:
            self.session_stats["explanations_generated"] += 1
    
    def _format_analysis_result(self, result: OrchestrationResult) -> Dict[str, Any]:
        """Format orchestration result for external consumption"""
        return {
            "success": True,
            "is_phishing": result.is_phishing,
            "confidence": result.confidence,
            "threat_level": "PHISHING EMAIL" if result.is_phishing else "LEGITIMATE EMAIL",
            "risk_level": self._get_risk_level(result.is_phishing, result.confidence),
            "processing_time": result.total_processing_time,
            "recommendation": result.recommendation,
            "explanation": (
                result.explanation_result.explanation_text 
                if result.explanation_result else None
            ),
            "model_versions": result.model_versions,
            "quality_score": result.overall_quality_score,
            "errors": result.errors if result.errors else []
        }
    
    def _get_risk_level(self, is_phishing: bool, confidence: float) -> str:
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
    
    def shutdown(self) -> None:
        """Gracefully shutdown the security center"""
        if self.orchestrator:
            asyncio.run(self.orchestrator.shutdown())
        
        print("🔄 Intelligent Security Center shutdown complete")


def main():
    """
    Main application entry point
    """
    print("=" * 70)
    print("🛡️ Intelligent Security Policy Center")
    print("=" * 70)
    print("🔍 AI-Driven Phishing Email Detection Platform")
    print("🧠 Dual-Model Architecture: Detection + Explanation")
    print("⚡ Professional English Interface")
    print("=" * 70)
    
    # Initialize security center
    security_center = IntelligentSecurityCenter()
    
    try:
        # Initialize the system
        if not security_center.initialize():
            print("❌ Failed to initialize the security center")
            return
        
        # Display menu and handle user choice
        while True:
            print(f"\n🎮 Select Operation Mode:")
            print(f"1. Quick Test (Predefined samples)")
            print(f"2. Interactive Analysis (Manual input)")
            print(f"3. Session Statistics")
            print(f"4. Performance Monitor & Optimization")
            print(f"5. Exit")
            
            choice = input(f"\n👉 Enter your choice [1-5]: ").strip()
            
            if choice == "1":
                security_center.quick_test()
            elif choice == "2":
                security_center.interactive_mode()
            elif choice == "3":
                stats = security_center.get_session_statistics()
                print(f"\n📈 Session Statistics:")
                print("=" * 40)
                for key, value in stats.items():
                    if isinstance(value, dict):
                        continue  # Skip nested dicts for brevity
                    print(f"{key}: {value}")
                print("=" * 40)
            elif choice == "4":
                security_center.show_performance_analysis()
            elif choice == "5":
                print(f"\n👋 Thank you for using Intelligent Security Policy Center!")
                break
            else:
                print(f"⚠️ Invalid choice. Please enter 1-5.")
    
    except KeyboardInterrupt:
        print(f"\n\n🔄 Interrupted by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")
        logger.error(f"Main application error: {str(e)}")
    finally:
        # Cleanup
        security_center.shutdown()


if __name__ == "__main__":
    main() 