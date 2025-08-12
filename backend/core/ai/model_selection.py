from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from .service import AIService
from .llm_manager import ModelType


class ModelDeployment(str, Enum):
    """Model deployment options"""
    LOCAL = "local"          # Run models locally
    VLLM = "vllm"           # Use vLLM for inference
    PYTORCH = "pytorch"      # Use PyTorch directly
    ONNX = "onnx"           # Use ONNX Runtime
    TENSORRT = "tensorrt"    # Use TensorRT


class ModelPreferences(BaseModel):
    """User preferences for AI models"""
    default_model: ModelType = ModelType.GEMMA_2B
    summarization_model: ModelType = ModelType.MISTRAL_SMALL
    code_model: ModelType = ModelType.MISTRAL_7B
    chat_model: ModelType = ModelType.GEMMA_7B
    vision_model: ModelType = ModelType.QWEN_25_VL
    deployment: ModelDeployment = ModelDeployment.LOCAL
    use_quantization: bool = True
    max_parallel_models: int = 2
    preload_models: List[ModelType] = [ModelType.GEMMA_2B]
    enable_caching: bool = True
    cache_dir: Optional[str] = None


class ModelSelection:
    """Helper for selecting appropriate models for tasks"""

    @staticmethod
    def get_model_for_task(task: str, preferences: ModelPreferences) -> ModelType:
        """Select the best model for a given task"""
        
        # Task-specific model selection
        if "summarize" in task.lower() or "summary" in task.lower():
            return preferences.summarization_model
        
        if "code" in task.lower() or "programming" in task.lower():
            return preferences.code_model
            
        if "image" in task.lower() or "picture" in task.lower():
            return preferences.vision_model
            
        if "chat" in task.lower() or "conversation" in task.lower():
            return preferences.chat_model
            
        # Default model for general tasks
        return preferences.default_model

    @staticmethod
    def get_fallback_model(failed_model: ModelType) -> ModelType:
        """Get a fallback model if the primary model fails"""
        
        # Fallback chain based on model size and capabilities
        fallback_chain = {
            ModelType.GEMMA_7B: ModelType.GEMMA_2B,
            ModelType.MISTRAL_7B: ModelType.MISTRAL_SMALL,
            ModelType.MISTRAL_SMALL: ModelType.GEMMA_2B,
            ModelType.QWEN_3: ModelType.MISTRAL_SMALL,
            ModelType.QWEN_25_VL: ModelType.QWEN_3,
            ModelType.QWEN_OMNI: ModelType.QWEN_3
        }
        
        return fallback_chain.get(failed_model, ModelType.GEMMA_2B)
