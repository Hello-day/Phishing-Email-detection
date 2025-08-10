"""
AI Model Configuration Management

This module provides centralized configuration management for all AI models
used in the Intelligent Security Policy Center.

Features:
- Default model configurations
- Environment-specific settings
- Model path validation
- Performance tuning parameters
"""

import os
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict
from enum import Enum


class ModelType(Enum):
    """
    Supported model types
    """
    DETECTION = "detection"
    EXPLANATION = "explanation"
    FALLBACK = "fallback"


class DeviceType(Enum):
    """
    Supported device types
    """
    AUTO = "auto"
    CPU = "cpu"
    CUDA = "cuda"


@dataclass
class DetectionModelConfig:
    """
    Configuration for phishing detection models
    """
    model_path: str = "./Llama-Phishsense-1B"
    model_type: str = "Llama-Phishsense-1B"
    base_model: str = "Llama-Guard-3-1B"
    fine_tuning: str = "LoRA"
    
    # Generation parameters
    max_new_tokens: int = 5
    temperature: float = 0.01
    do_sample: bool = False
    
    # Performance settings
    load_in_4bit: bool = False
    device: str = "auto"
    
    # Prompt settings
    prompt_template: str = "Classify the following text as phishing or not. Respond with 'TRUE' or 'FALSE':\n\n{email_text}\nAnswer:"
    
    def validate(self) -> bool:
        """Validate configuration settings"""
        if not os.path.exists(self.model_path):
            return False
        
        if self.max_new_tokens < 1 or self.max_new_tokens > 100:
            return False
        
        if self.temperature < 0.0 or self.temperature > 2.0:
            return False
        
        return True


@dataclass
class ExplanationModelConfig:
    """
    Configuration for explanation generation models
    """
    model_path: str = "./Llama-3.2-1B-Pure"
    model_type: str = "Llama-3.2-1B-Instruct"
    purpose: str = "Chain-of-Thought Explanation Generation"
    
    # Generation parameters
    max_new_tokens: int = 1200
    temperature: float = 0.75
    top_p: float = 0.9
    top_k: int = 50
    repetition_penalty: float = 1.15
    do_sample: bool = True
    
    # Performance settings
    device: str = "auto"
    torch_dtype: str = "bfloat16"  # or "float32" for CPU
    
    # Quality control
    min_explanation_length: int = 120
    quality_threshold: float = 0.6
    
    def validate(self) -> bool:
        """Validate configuration settings"""
        if not os.path.exists(self.model_path):
            return False
        
        if self.max_new_tokens < 50 or self.max_new_tokens > 2048:
            return False
        
        if self.temperature < 0.0 or self.temperature > 2.0:
            return False
        
        if self.top_p < 0.0 or self.top_p > 1.0:
            return False
        
        return True


@dataclass
class OrchestratorConfig:
    """
    Configuration for the AI model orchestrator
    """
    # Model paths
    detection_model_path: str = "./Llama-Phishsense-1B"
    explanation_model_path: str = "./Llama-3.2-1B-Pure"
    
    # Processing settings
    default_strategy: str = "hybrid"
    enable_async: bool = True
    enable_explanation: bool = True
    explanation_type: str = "detailed"
    
    # Performance settings
    device: str = "auto"
    max_concurrent_requests: int = 10
    request_timeout: float = 30.0
    
    # Quality control
    min_confidence_threshold: float = 0.3
    enable_fallback: bool = True
    
    def validate(self) -> bool:
        """Validate configuration settings"""
        if not os.path.exists(self.detection_model_path):
            return False
        
        if not os.path.exists(self.explanation_model_path):
            return False
        
        if self.default_strategy not in ["hybrid", "sequential", "detection_only", "fallback"]:
            return False
        
        return True


class ModelConfigManager:
    """
    Central configuration manager for AI models
    """
    
    def __init__(self, config_file: Optional[str] = None):
        """
        Initialize the configuration manager
        
        Args:
            config_file: Optional path to configuration file
        """
        self.config_file = config_file
        self.detection_config = DetectionModelConfig()
        self.explanation_config = ExplanationModelConfig()
        self.orchestrator_config = OrchestratorConfig()
        
        # Load configuration if file provided
        if config_file and os.path.exists(config_file):
            self.load_from_file(config_file)
    
    def get_detection_config(self) -> DetectionModelConfig:
        """Get detection model configuration"""
        return self.detection_config
    
    def get_explanation_config(self) -> ExplanationModelConfig:
        """Get explanation model configuration"""
        return self.explanation_config
    
    def get_orchestrator_config(self) -> OrchestratorConfig:
        """Get orchestrator configuration"""
        return self.orchestrator_config
    
    def update_detection_config(self, **kwargs) -> None:
        """Update detection model configuration"""
        for key, value in kwargs.items():
            if hasattr(self.detection_config, key):
                setattr(self.detection_config, key, value)
    
    def update_explanation_config(self, **kwargs) -> None:
        """Update explanation model configuration"""
        for key, value in kwargs.items():
            if hasattr(self.explanation_config, key):
                setattr(self.explanation_config, key, value)
    
    def update_orchestrator_config(self, **kwargs) -> None:
        """Update orchestrator configuration"""
        for key, value in kwargs.items():
            if hasattr(self.orchestrator_config, key):
                setattr(self.orchestrator_config, key, value)
    
    def validate_all_configs(self) -> Dict[str, bool]:
        """
        Validate all configurations
        
        Returns:
            Dict with validation results for each config
        """
        return {
            "detection": self.detection_config.validate(),
            "explanation": self.explanation_config.validate(),
            "orchestrator": self.orchestrator_config.validate()
        }
    
    def get_device_from_env(self) -> str:
        """
        Get device setting from environment
        
        Returns:
            Device string based on environment and availability
        """
        # Check environment variable
        env_device = os.getenv("PHISHING_DETECTOR_DEVICE")
        if env_device:
            return env_device.lower()
        
        # Auto-detect based on availability
        try:
            import torch
            if torch.cuda.is_available():
                return "cuda"
            else:
                return "cpu"
        except ImportError:
            return "cpu"
    
    def auto_configure_device(self) -> None:
        """Auto-configure device settings for all models"""
        device = self.get_device_from_env()
        
        self.detection_config.device = device
        self.explanation_config.device = device
        self.orchestrator_config.device = device
        
        # Adjust torch_dtype based on device
        if device == "cuda":
            self.explanation_config.torch_dtype = "bfloat16"
        else:
            self.explanation_config.torch_dtype = "float32"
    
    def load_from_file(self, config_file: str) -> bool:
        """
        Load configuration from file
        
        Args:
            config_file: Path to configuration file
            
        Returns:
            bool: True if loaded successfully
        """
        try:
            import json
            
            with open(config_file, 'r') as f:
                config_data = json.load(f)
            
            # Update configurations from file
            if "detection" in config_data:
                self.update_detection_config(**config_data["detection"])
            
            if "explanation" in config_data:
                self.update_explanation_config(**config_data["explanation"])
            
            if "orchestrator" in config_data:
                self.update_orchestrator_config(**config_data["orchestrator"])
            
            return True
            
        except Exception as e:
            print(f"Failed to load configuration from {config_file}: {str(e)}")
            return False
    
    def save_to_file(self, config_file: str) -> bool:
        """
        Save configuration to file
        
        Args:
            config_file: Path to save configuration
            
        Returns:
            bool: True if saved successfully
        """
        try:
            import json
            
            config_data = {
                "detection": asdict(self.detection_config),
                "explanation": asdict(self.explanation_config),
                "orchestrator": asdict(self.orchestrator_config)
            }
            
            with open(config_file, 'w') as f:
                json.dump(config_data, f, indent=2)
            
            return True
            
        except Exception as e:
            print(f"Failed to save configuration to {config_file}: {str(e)}")
            return False
    
    def get_all_configs(self) -> Dict[str, Dict[str, Any]]:
        """
        Get all configurations as dictionaries
        
        Returns:
            Dict containing all configuration data
        """
        return {
            "detection": asdict(self.detection_config),
            "explanation": asdict(self.explanation_config),
            "orchestrator": asdict(self.orchestrator_config)
        }
    
    def print_config_summary(self) -> None:
        """Print a summary of current configuration"""
        print("🔧 AI Model Configuration Summary")
        print("=" * 50)
        
        print(f"\n🔍 Detection Model:")
        print(f"   Path: {self.detection_config.model_path}")
        print(f"   Type: {self.detection_config.model_type}")
        print(f"   Device: {self.detection_config.device}")
        print(f"   Max Tokens: {self.detection_config.max_new_tokens}")
        print(f"   Temperature: {self.detection_config.temperature}")
        
        print(f"\n🧠 Explanation Model:")
        print(f"   Path: {self.explanation_config.model_path}")
        print(f"   Type: {self.explanation_config.model_type}")
        print(f"   Device: {self.explanation_config.device}")
        print(f"   Max Tokens: {self.explanation_config.max_new_tokens}")
        print(f"   Temperature: {self.explanation_config.temperature}")
        
        print(f"\n🎯 Orchestrator:")
        print(f"   Strategy: {self.orchestrator_config.default_strategy}")
        print(f"   Device: {self.orchestrator_config.device}")
        print(f"   Async: {self.orchestrator_config.enable_async}")
        print(f"   Explanations: {self.orchestrator_config.enable_explanation}")
        
        # Validation status
        validation = self.validate_all_configs()
        print(f"\n✅ Validation Status:")
        for config_name, is_valid in validation.items():
            status = "✅ Valid" if is_valid else "❌ Invalid"
            print(f"   {config_name}: {status}")


# Global configuration manager instance
_config_manager = None

def get_config_manager() -> ModelConfigManager:
    """Get the global configuration manager instance"""
    global _config_manager
    if _config_manager is None:
        _config_manager = ModelConfigManager()
        _config_manager.auto_configure_device()
    return _config_manager

def create_config_manager(config_file: Optional[str] = None) -> ModelConfigManager:
    """
    Create a new configuration manager instance
    
    Args:
        config_file: Optional configuration file path
        
    Returns:
        ModelConfigManager instance
    """
    manager = ModelConfigManager(config_file)
    manager.auto_configure_device()
    return manager


if __name__ == "__main__":
    # Example usage
    print("🔧 Model Configuration Manager Test")
    print("=" * 50)
    
    # Create configuration manager
    config_manager = create_config_manager()
    
    # Print configuration summary
    config_manager.print_config_summary()
    
    # Test validation
    validation_results = config_manager.validate_all_configs()
    print(f"\n📊 Validation Results:")
    for config_name, is_valid in validation_results.items():
        print(f"   {config_name}: {'✅ Pass' if is_valid else '❌ Fail'}")
    
    # Test configuration updates
    print(f"\n🔄 Testing configuration updates...")
    config_manager.update_detection_config(temperature=0.02)
    config_manager.update_explanation_config(max_new_tokens=600)
    
    print("✅ Configuration updates applied")
    print(f"   Detection temperature: {config_manager.detection_config.temperature}")
    print(f"   Explanation max tokens: {config_manager.explanation_config.max_new_tokens}") 