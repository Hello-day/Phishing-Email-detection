"""
Local Phishing Detection Module

This module implements the core phishing detection functionality using the
Llama-Phishsense-1B model with LoRA adapters for efficient local inference.

Architecture:
- Base Model: Llama-Guard-3-1B (specialized safety classifier)
- Fine-tuning: LoRA (Low-Rank Adaptation) for phishing-specific features
- Output: Binary classification (TRUE/FALSE) for phishing detection
"""

import torch
import os
from typing import Optional, Dict, Any, Tuple
from transformers import (
    AutoTokenizer, 
    LlamaForCausalLM,
    LlamaConfig
)
from peft import PeftModel
from safetensors import safe_open
import logging
from dataclasses import dataclass

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class DetectionResult:
    """
    Detection result data structure
    """
    is_phishing: bool
    confidence: float
    raw_output: str
    processing_time: float
    model_version: str


class LocalPhishingDetector:
    """
    Local phishing email detection using Llama-Phishsense-1B model
    
    This class implements the core detection logic with the following features:
    - Manual model loading to handle transformers auto-loading issues
    - LoRA adapter integration for specialized phishing detection
    - Optimized inference parameters based on research paper specifications
    - Robust result parsing with fallback mechanisms
    """
    
    def __init__(
        self,
        model_path: str = "./Llama-Phishsense-1B",
        device: Optional[str] = None,
        load_in_4bit: bool = False
    ):
        """
        Initialize the local phishing detector
        
        Args:
            model_path: Path to the Llama-Phishsense-1B model directory
            device: Target device ('cuda', 'cpu', or None for auto-detection)
            load_in_4bit: Whether to use 4-bit quantization for memory efficiency
        """
        self.model_path = model_path
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.load_in_4bit = load_in_4bit
        
        # Model components
        self.tokenizer: Optional[AutoTokenizer] = None
        self.model: Optional[PeftModel] = None
        self.is_loaded = False
        
        logger.info(f"LocalPhishingDetector initialized - Device: {self.device}")
    
    def load_model(self) -> bool:
        """
        Load the Llama-Phishsense-1B model with LoRA adapters
        
        Returns:
            bool: True if model loaded successfully, False otherwise
        """
        try:
            logger.info("Loading Llama-Phishsense-1B detection model...")
            
            # Step 1: Load tokenizer
            logger.info("Loading tokenizer...")
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.model_path,
                local_files_only=True
            )
            
            # Step 2: Manual base model loading to avoid auto-loading issues
            logger.info("Loading base model manually...")
            config_path = os.path.join(self.model_path, "config.json")
            config = LlamaConfig.from_pretrained(config_path, local_files_only=True)
            
            base_model = LlamaForCausalLM(config)
            
            # Step 3: Load model weights
            model_file = os.path.join(self.model_path, "model.safetensors")
            logger.info(f"Loading model weights from: {model_file}")
            
            with safe_open(model_file, framework="pt", device="cpu") as f:
                state_dict = {}
                for key in f.keys():
                    state_dict[key] = f.get_tensor(key)
            
            base_model.load_state_dict(state_dict, strict=False)
            
            # Step 4: Load LoRA adapters
            logger.info("Loading LoRA adapters...")
            self.model = PeftModel.from_pretrained(
                base_model, 
                self.model_path,
                local_files_only=True
            )
            
            # Step 5: Move to target device
            if self.device == "cuda":
                self.model = self.model.to('cuda')
                logger.info("Model moved to GPU")
            else:
                logger.info("Model running on CPU")
            
            self.is_loaded = True
            logger.info("✅ Llama-Phishsense-1B model loaded successfully")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to load model: {str(e)}")
            self.is_loaded = False
            return False
    
    def predict(self, email_text: str) -> DetectionResult:
        """
        Predict whether an email is phishing using the local model
        
        Args:
            email_text: The email content to analyze
            
        Returns:
            DetectionResult: Detailed prediction result
            
        Raises:
            RuntimeError: If model is not loaded
        """
        if not self.is_loaded:
            raise RuntimeError("Model not loaded. Call load_model() first.")
        
        import time
        start_time = time.time()
        
        try:
            # Build prompt using paper-specified format
            prompt = self._build_detection_prompt(email_text)
            
            # Tokenize input
            inputs = self.tokenizer(prompt, return_tensors="pt")
            if self.device == "cuda":
                inputs = {key: value.to('cuda') for key, value in inputs.items()}
            
            # Model inference with paper-specified parameters
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=5,           # Paper specification
                    temperature=0.01,           # Paper specification
                    do_sample=False,            # Paper specification
                    pad_token_id=self.tokenizer.eos_token_id,
                    eos_token_id=self.tokenizer.eos_token_id
                )
            
            # Decode and parse result
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            is_phishing, confidence = self._parse_prediction(response, prompt)
            
            processing_time = time.time() - start_time
            
            return DetectionResult(
                is_phishing=is_phishing,
                confidence=confidence,
                raw_output=response,
                processing_time=processing_time,
                model_version="Llama-Phishsense-1B"
            )
            
        except Exception as e:
            processing_time = time.time() - start_time
            logger.error(f"Prediction failed: {str(e)}")
            
            # Return safe fallback result
            return DetectionResult(
                is_phishing=False,  # Conservative default
                confidence=0.0,
                raw_output=f"Error: {str(e)}",
                processing_time=processing_time,
                model_version="Llama-Phishsense-1B"
            )
    
    def _build_detection_prompt(self, email_text: str) -> str:
        """
        Build the detection prompt using paper-specified format
        
        Args:
            email_text: Email content to analyze
            
        Returns:
            str: Formatted prompt for the model
        """
        return f"Classify the following text as phishing or not. Respond with 'TRUE' for phishing or 'FALSE' for legitimate:\n\n{email_text}\n\nAnswer:"
    
    def _parse_prediction(self, response: str, prompt: str) -> Tuple[bool, float]:
        """
        Parse the model response to extract prediction and confidence
        
        Args:
            response: Raw model output
            prompt: Original prompt (for cleaning)
            
        Returns:
            Tuple[bool, float]: (is_phishing, confidence_score)
        """
        try:
            # Extract the answer part
            if "Answer:" in response:
                answer_part = response.split("Answer:")[-1].strip().upper()
                
                if "TRUE" in answer_part:
                    return True, 0.9  # High confidence for clear TRUE
                elif "FALSE" in answer_part:
                    return False, 0.9  # High confidence for clear FALSE
            
            # Fallback: check entire response
            response_upper = response.upper()
            
            # Count occurrences to handle cases like "TRUETRUEQUESTION"
            true_count = response_upper.count("TRUE")
            false_count = response_upper.count("FALSE")
            
            if true_count > false_count:
                return True, 0.7  # Medium confidence - more TRUEs
            elif false_count > true_count:
                return False, 0.7  # Medium confidence - more FALSEs
            elif true_count > 0 and false_count == 0:
                return True, 0.7  # Medium confidence - only TRUEs
            elif false_count > 0 and true_count == 0:
                return False, 0.7  # Medium confidence - only FALSEs
            else:
                # Truly ambiguous result - default to safe (not phishing)
                logger.warning(f"Ambiguous prediction result: {response}")
                return False, 0.3  # Low confidence
                
        except Exception as e:
            logger.error(f"Failed to parse prediction: {str(e)}")
            return False, 0.0  # Error fallback
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        Get information about the loaded model
        
        Returns:
            Dict containing model information
        """
        return {
            "model_path": self.model_path,
            "device": self.device,
            "is_loaded": self.is_loaded,
            "load_in_4bit": self.load_in_4bit,
            "model_type": "Llama-Phishsense-1B",
            "base_model": "Llama-Guard-3-1B",
            "fine_tuning": "LoRA (Low-Rank Adaptation)"
        }
    
    def unload_model(self):
        """
        Unload the model to free memory
        """
        if self.model is not None:
            del self.model
            self.model = None
        
        if self.tokenizer is not None:
            del self.tokenizer
            self.tokenizer = None
        
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
        self.is_loaded = False
        logger.info("Model unloaded successfully")


# Factory function for easy instantiation
def create_local_detector(
    model_path: str = "./Llama-Phishsense-1B",
    device: Optional[str] = None,
    auto_load: bool = True
) -> LocalPhishingDetector:
    """
    Factory function to create and optionally load a LocalPhishingDetector
    
    Args:
        model_path: Path to model directory
        device: Target device
        auto_load: Whether to automatically load the model
        
    Returns:
        LocalPhishingDetector instance
    """
    detector = LocalPhishingDetector(model_path=model_path, device=device)
    
    if auto_load:
        success = detector.load_model()
        if not success:
            logger.warning("Failed to auto-load model during creation")
    
    return detector


if __name__ == "__main__":
    # Example usage
    print("🔍 Local Phishing Detector Test")
    print("=" * 50)
    
    # Create detector
    detector = create_local_detector()
    
    if detector.is_loaded:
        # Test samples
        test_emails = [
            "URGENT: Your account will be suspended! Click here immediately to verify: http://fake-bank.com/verify",
            "Dear colleague, please find the meeting notes attached. Best regards, John from HR."
        ]
        
        for i, email in enumerate(test_emails, 1):
            print(f"\n📧 Test Email {i}:")
            print(f"Content: {email[:60]}...")
            
            result = detector.predict(email)
            
            status = "🚨 PHISHING" if result.is_phishing else "✅ LEGITIMATE"
            print(f"Result: {status}")
            print(f"Confidence: {result.confidence:.2f}")
            print(f"Processing Time: {result.processing_time:.3f}s")
    else:
        print("❌ Failed to load model for testing") 