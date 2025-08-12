#!/usr/bin/env python3
import asyncio
import torch
from pathlib import Path
from core.ai.llm_manager import LLMManager, ModelType
from core.ai.model_optimizer import ModelOptimizer
from core.ai.model_selection import ModelPreferences, ModelDeployment
from core.ai.model_cache import ModelCache

async def initialize_models():
    """Initialize and optimize AI models"""
    print("Initializing AI models...")
    
    # Create cache directory
    cache_dir = Path.home() / ".ai_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    
    # Initialize components
    cache = ModelCache(str(cache_dir))
    optimizer = ModelOptimizer()
    llm_manager = LLMManager()
    
    # Default preferences
    preferences = ModelPreferences(
        deployment=ModelDeployment.LOCAL if torch.cuda.is_available() else ModelDeployment.ONNX,
        use_quantization=True,
        max_parallel_models=2 if torch.cuda.is_available() else 1,
        preload_models=[ModelType.GEMMA_2B],
        enable_caching=True,
        cache_dir=str(cache_dir)
    )
    
    # Initialize base models
    print("Loading base models...")
    for model_type in preferences.preload_models:
        try:
            print(f"Loading {model_type.value}...")
            optimized_model = await optimizer.optimize_model(
                model_type=model_type,
                deployment=preferences.deployment,
                quantize=preferences.use_quantization
            )
            
            # Cache model weights
            if preferences.enable_caching:
                cache.save_model_weights(
                    model_type.value,
                    optimized_model.state_dict(),
                    quantized=preferences.use_quantization
                )
                
            print(f"Successfully loaded {model_type.value}")
            
        except Exception as e:
            print(f"Error loading {model_type.value}: {str(e)}")
            continue
    
    print("Model initialization complete!")
    
    # Return components for use
    return {
        "cache": cache,
        "optimizer": optimizer,
        "llm_manager": llm_manager,
        "preferences": preferences
    }

def main():
    """Main initialization function"""
    asyncio.run(initialize_models())

if __name__ == "__main__":
    main()
