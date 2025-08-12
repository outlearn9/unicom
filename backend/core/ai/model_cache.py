from typing import Dict, Any, Optional
from pathlib import Path
import json
import torch
import hashlib
from datetime import datetime, timedelta


class ModelCache:
    """Cache for model outputs and weights"""

    def __init__(self, cache_dir: Optional[str] = None, max_cache_size: int = 1024):
        self.cache_dir = Path(cache_dir) if cache_dir else Path.home() / ".ai_cache"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.max_cache_size = max_cache_size
        self.response_cache: Dict[str, Any] = {}
        self.cache_ttl = timedelta(hours=24)

    def _get_cache_key(self, prompt: str, model_name: str, params: Dict[str, Any]) -> str:
        """Generate a unique cache key"""
        cache_data = f"{prompt}_{model_name}_{json.dumps(params, sort_keys=True)}"
        return hashlib.sha256(cache_data.encode()).hexdigest()

    def get_cached_response(self, prompt: str, model_name: str, params: Dict[str, Any]) -> Optional[Any]:
        """Get cached response if available"""
        cache_key = self._get_cache_key(prompt, model_name, params)
        
        if cache_key in self.response_cache:
            cached_item = self.response_cache[cache_key]
            if datetime.now() - cached_item["timestamp"] < self.cache_ttl:
                return cached_item["response"]
            else:
                del self.response_cache[cache_key]
        
        return None

    def cache_response(self, prompt: str, model_name: str, params: Dict[str, Any], response: Any):
        """Cache a model response"""
        cache_key = self._get_cache_key(prompt, model_name, params)
        
        # Implement LRU cache
        if len(self.response_cache) >= self.max_cache_size:
            # Remove oldest item
            oldest_key = min(self.response_cache.keys(), 
                           key=lambda k: self.response_cache[k]["timestamp"])
            del self.response_cache[oldest_key]
        
        self.response_cache[cache_key] = {
            "response": response,
            "timestamp": datetime.now()
        }

    def save_model_weights(self, model_name: str, weights: Any, quantized: bool = False):
        """Save model weights to cache"""
        weights_dir = self.cache_dir / "weights"
        weights_dir.mkdir(exist_ok=True)
        
        filename = f"{model_name}_{'quantized' if quantized else 'full'}.pt"
        torch.save(weights, weights_dir / filename)

    def load_model_weights(self, model_name: str, quantized: bool = False) -> Optional[Any]:
        """Load model weights from cache"""
        weights_dir = self.cache_dir / "weights"
        filename = f"{model_name}_{'quantized' if quantized else 'full'}.pt"
        weights_path = weights_dir / filename
        
        if weights_path.exists():
            return torch.load(weights_path)
        return None

    def clear_old_cache(self):
        """Clear expired cache entries"""
        current_time = datetime.now()
        keys_to_delete = [
            key for key, item in self.response_cache.items()
            if current_time - item["timestamp"] > self.cache_ttl
        ]
        for key in keys_to_delete:
            del self.response_cache[key]
