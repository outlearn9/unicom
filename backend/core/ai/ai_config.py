"""
AI Configuration - Cloud-First Safety Settings
Prevents local model loading that could hang the machine
"""

import os
from typing import Dict, List, Any
from enum import Enum


class ModelDeployment(str, Enum):
    """Model deployment strategy - CLOUD FIRST"""
    CLOUD_ONLY = "cloud_only"          # DEFAULT: Only cloud APIs
    CLOUD_WITH_FALLBACK = "cloud_fallback"  # Cloud first, then local if specified
    LOCAL_ONLY = "local_only"          # LOCAL DISABLED BY DEFAULT


class AIConfig:
    """AI Configuration with safety-first approach"""
    
    # SAFETY: Default to cloud-only deployment
    DEFAULT_DEPLOYMENT = ModelDeployment.CLOUD_ONLY
    
    # SAFETY: Local models disabled by default
    ALLOW_LOCAL_MODELS = False
    
    # Cloud provider priority (fallback order)
    CLOUD_PROVIDER_PRIORITY = [
        "openai",      # Primary
        "anthropic",   # Fallback 1  
        "groq",        # Fallback 2
        "together",    # Fallback 3
    ]
    
    # Environment variables for cloud APIs
    CLOUD_API_KEYS = {
        "openai": os.getenv("OPENAI_API_KEY"),
        "anthropic": os.getenv("ANTHROPIC_API_KEY"),
        "groq": os.getenv("GROQ_API_KEY"),
        "together": os.getenv("TOGETHER_API_KEY"),
        "openrouter": os.getenv("OPENROUTER_API_KEY"),
    }
    
    # Cloud model mappings
    CLOUD_MODELS = {
        "openai": [
            "gpt-4-turbo-preview",
            "gpt-4-turbo", 
            "gpt-4",
            "gpt-3.5-turbo"
        ],
        "anthropic": [
            "claude-3-opus-20240229",
            "claude-3-sonnet-20240229",
            "claude-3-haiku-20240307"
        ],
        "groq": [
            "mixtral-8x7b-32768",
            "llama3-70b-8192",
            "gemma-7b-it"
        ]
    }
    
    # LOCAL MODELS DISABLED - Uncomment only if explicitly needed
    LOCAL_MODELS_DISABLED = [
        # "google/gemma-2b",        # DISABLED: Could hang system
        # "google/gemma-7b",        # DISABLED: Could hang system  
        # "mistralai/Mistral-7B-v0.1",  # DISABLED: Could hang system
        # "facebook/bart-large-cnn",     # DISABLED: Could hang system
        # "distilbert-base-uncased",     # DISABLED: Could hang system
    ]
    
    @classmethod
    def get_available_providers(cls) -> List[str]:
        """Get list of cloud providers with valid API keys"""
        available = []
        for provider, api_key in cls.CLOUD_API_KEYS.items():
            if api_key and api_key.strip():
                available.append(provider)
        return available
    
    @classmethod
    def is_cloud_mode_enabled(cls) -> bool:
        """Check if cloud mode is enabled"""
        return cls.DEFAULT_DEPLOYMENT == ModelDeployment.CLOUD_ONLY
    
    @classmethod
    def are_local_models_disabled(cls) -> bool:
        """Check if local models are disabled (safety check)"""
        return not cls.ALLOW_LOCAL_MODELS
    
    @classmethod
    def get_fallback_strategy(cls) -> Dict[str, Any]:
        """Get the complete fallback strategy"""
        return {
            "deployment_mode": cls.DEFAULT_DEPLOYMENT.value,
            "local_models_disabled": cls.are_local_models_disabled(),
            "cloud_provider_order": cls.CLOUD_PROVIDER_PRIORITY,
            "available_providers": cls.get_available_providers(),
            "total_cloud_models": sum(len(models) for models in cls.CLOUD_MODELS.values()),
            "safety_warning": "Local models disabled by default to prevent system hang"
        }

    @classmethod
    def enable_local_models(cls, enable: bool = False):
        """
        Enable local models - USE WITH CAUTION!
        This method requires explicit confirmation to prevent accidental activation
        """
        if enable:
            print("⚠️  WARNING: Enabling local models may cause system hang!")
            print("⚠️  WARNING: Ensure you have adequate RAM and GPU resources!")
            print("⚠️  WARNING: Consider using cloud APIs instead!")
            cls.ALLOW_LOCAL_MODELS = True
        else:
            print("✅ Local models disabled - cloud-only mode active")
            cls.ALLOW_LOCAL_MODELS = False


# Export the configuration
ai_config = AIConfig()

# Safety check on import
if __name__ == "__main__":
    print("🔒 AI Configuration loaded:")
    print(f"   - Cloud-only mode: {ai_config.is_cloud_mode_enabled()}")
    print(f"   - Local models disabled: {ai_config.are_local_models_disabled()}")
    print(f"   - Available providers: {ai_config.get_available_providers()}")
    print("\n✅ Safe AI configuration active - no local models will be loaded")
