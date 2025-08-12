from typing import List, Dict, Any, Optional, Union
from enum import Enum
import torch
import httpx
import asyncio
from datetime import datetime
from pydantic import BaseModel, Field
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    pipeline,
    PreTrainedModel,
    PreTrainedTokenizer
)
from vllm import LLM
import anthropic
from huggingface_hub import hf_hub_download


class ModelProvider(str, Enum):
    """Model providers"""
    LOCAL = "local"
    OPENROUTER = "openrouter"
    GROQ = "groq"
    ANTHROPIC = "anthropic"


class ModelType(str, Enum):
    """Available LLM models"""
    # OpenRouter Models
    CLAUDE3_OPUS = "anthropic/claude-3-opus"
    GPT4_TURBO = "openai/gpt-4-turbo"
    MIXTRAL = "mistralai/mixtral-8x7b"
    SOLAR = "upstage/solar-0-70b"
    
    # Groq Models
    GROQ_MIXTRAL = "mixtral-8x7b-32768"
    GROQ_LLAMA = "llama2-70b-4096"
    GROQ_GEMMA = "gemma-7b-it"
    
    # Local Models
    LOCAL_LLAMA = "llama-4-scout"
    LOCAL_GEMMA = "google/gemma-7b"
    LOCAL_MISTRAL = "mistralai/Mistral-7B-v0.1"
    
    # Anthropic Models (for existing integration)
    CLAUDE = "claude-3-opus-20240229"
    COMMAND_R = "command-r-plus"
    FALCON_2 = "tiiuae/falcon-2"
    VOXTRAL_SMALL = "voxtral/voxtral-small"
    VOXTRAL_MINI = "voxtral/voxtral-mini"
    QWEN_3 = "Qwen/Qwen3"
    QWEN_25_VL = "Qwen/Qwen2.5-VL"
    QWEN_OMNI = "Qwen/Qwen-omni"
    GROK_15 = "xai/grok-1.5"


class ModelConfig(BaseModel):
    """Configuration for a model"""
    name: ModelType
    path: str
    max_tokens: int
    requires_gpu: bool
    quantization: Optional[str] = None  # "4bit", "8bit", None
    context_window: int
    system_prompt: Optional[str] = None


class ModelCapabilities(BaseModel):
    """Capabilities of a model"""
    text_generation: bool = True
    chat: bool = True
    code_generation: bool = False
    vision: bool = False
    audio: bool = False
    multilingual: bool = False
    max_tokens: int = 2048


class ModelResponse(BaseModel):
    """Response from a model"""
    text: str
    tokens_used: int
    model_name: str
    provider: ModelProvider
    confidence: Optional[float] = None
    latency: Optional[float] = None
    raw_response: Optional[Dict[str, Any]] = None


class LLMManager:
    """Manager for handling multiple LLM models and cloud providers"""

    def __init__(
        self,
        openrouter_config: Optional[OpenRouterConfig] = None,
        groq_config: Optional[GroqConfig] = None,
        device: str = "cuda" if torch.cuda.is_available() else "cpu"
    ):
        self.device = device
        self.loaded_models: Dict[ModelType, tuple[PreTrainedModel, PreTrainedTokenizer]] = {}
        self.model_configs = self._initialize_configs()
        
        # Initialize cloud clients
        self.openrouter_client = httpx.AsyncClient(
            base_url=openrouter_config.api_base,
            headers={"Authorization": f"Bearer {openrouter_config.api_key}"}
        ) if openrouter_config else None
        
        self.groq_client = httpx.AsyncClient(
            base_url=groq_config.api_base,
            headers={"Authorization": f"Bearer {groq_config.api_key}"}
        ) if groq_config else None
        
        self.openrouter_config = openrouter_config
        self.groq_config = groq_config
        
        self._initialize_default_model()

    async def generate_with_openrouter(
        self,
        prompt: str,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> ModelResponse:
        """Generate response using OpenRouter"""
        if not self.openrouter_client:
            raise ValueError("OpenRouter is not configured")

        start_time = datetime.now()
        response = await self.openrouter_client.post(
            "/chat/completions",
            json={
                "model": model or self.openrouter_config.default_model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": temperature,
                "max_tokens": max_tokens
            }
        )
        response.raise_for_status()
        data = response.json()
        
        return ModelResponse(
            text=data["choices"][0]["message"]["content"],
            tokens_used=data["usage"]["total_tokens"],
            model_name=data["model"],
            provider=ModelProvider.OPENROUTER,
            latency=(datetime.now() - start_time).total_seconds(),
            raw_response=data
        )

    async def generate_with_groq(
        self,
        prompt: str,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> ModelResponse:
        """Generate response using Groq"""
        if not self.groq_client:
            raise ValueError("Groq is not configured")

        start_time = datetime.now()
        response = await self.groq_client.post(
            "/chat/completions",
            json={
                "model": model or self.groq_config.default_model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": temperature,
                "max_tokens": max_tokens
            }
        )
        response.raise_for_status()
        data = response.json()
        
        return ModelResponse(
            text=data["choices"][0]["message"]["content"],
            tokens_used=data["usage"]["total_tokens"],
            model_name=data["model"],
            provider=ModelProvider.GROQ,
            latency=(datetime.now() - start_time).total_seconds(),
            raw_response=data
        )

    async def generate_with_fallback(
        self,
        prompt: str,
        preferred_provider: ModelProvider,
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> ModelResponse:
        """Generate response with automatic fallback between providers"""
        try:
            if preferred_provider == ModelProvider.OPENROUTER:
                return await self.generate_with_openrouter(
                    prompt, temperature=temperature, max_tokens=max_tokens
                )
            elif preferred_provider == ModelProvider.GROQ:
                return await self.generate_with_groq(
                    prompt, temperature=temperature, max_tokens=max_tokens
                )
            else:
                # Use local model as last resort
                return await self.generate(prompt)
        except Exception as e:
            # If preferred provider fails, try alternatives
            fallback_order = [
                ModelProvider.OPENROUTER,
                ModelProvider.GROQ,
                ModelProvider.LOCAL
            ]
            fallback_order.remove(preferred_provider)
            
            for provider in fallback_order:
                try:
                    if provider == ModelProvider.OPENROUTER and self.openrouter_client:
                        return await self.generate_with_openrouter(
                            prompt, temperature=temperature, max_tokens=max_tokens
                        )
                    elif provider == ModelProvider.GROQ and self.groq_client:
                        return await self.generate_with_groq(
                            prompt, temperature=temperature, max_tokens=max_tokens
                        )
                    elif provider == ModelProvider.LOCAL:
                        return await self.generate(prompt)
                except:
                    continue
            
            raise ValueError("All providers failed")

    async def close(self):
        """Close HTTP clients"""
        if self.openrouter_client:
            await self.openrouter_client.aclose()
        if self.groq_client:
            await self.groq_client.aclose()

    def _initialize_configs(self) -> Dict[ModelType, ModelConfig]:
        """Initialize configurations for all supported models"""
        return {
            ModelType.GEMMA_2B: ModelConfig(
                name=ModelType.GEMMA_2B,
                path="google/gemma-2b",
                max_tokens=8192,
                requires_gpu=False,
                context_window=8192,
                system_prompt="You are a helpful AI assistant."
            ),
            ModelType.GEMMA_7B: ModelConfig(
                name=ModelType.GEMMA_7B,
                path="google/gemma-7b",
                max_tokens=8192,
                requires_gpu=True,
                context_window=8192,
                system_prompt="You are a helpful AI assistant."
            ),
            ModelType.MISTRAL_7B: ModelConfig(
                name=ModelType.MISTRAL_7B,
                path="mistralai/Mistral-7B-v0.1",
                max_tokens=8192,
                requires_gpu=True,
                quantization="4bit",
                context_window=8192,
                system_prompt="You are a helpful AI assistant."
            ),
            ModelType.MISTRAL_SMALL: ModelConfig(
                name=ModelType.MISTRAL_SMALL,
                path="mistralai/Mistral-3.2B",
                max_tokens=4096,
                requires_gpu=True,
                quantization="8bit",
                context_window=4096,
                system_prompt="You are a helpful AI assistant."
            ),
            # Add other model configs...
        }

    def _initialize_default_model(self):
        """Initialize the default model (Gemma-2B)"""
        self.load_model(ModelType.GEMMA_2B)

    async def load_model(self, model_type: ModelType) -> None:
        """Load a model into memory"""
        if model_type in self.loaded_models:
            return

        config = self.model_configs[model_type]
        
        try:
            if config.quantization:
                # Load with quantization for memory efficiency
                model = AutoModelForCausalLM.from_pretrained(
                    config.path,
                    device_map="auto",
                    load_in_4bit=config.quantization == "4bit",
                    load_in_8bit=config.quantization == "8bit"
                )
            else:
                model = AutoModelForCausalLM.from_pretrained(
                    config.path,
                    device_map="auto"
                )
            
            tokenizer = AutoTokenizer.from_pretrained(config.path)
            self.loaded_models[model_type] = (model, tokenizer)
            
        except Exception as e:
            print(f"Error loading model {model_type}: {str(e)}")
            raise

    async def unload_model(self, model_type: ModelType) -> None:
        """Unload a model from memory"""
        if model_type in self.loaded_models:
            # Clear from memory
            del self.loaded_models[model_type]
            torch.cuda.empty_cache()

    async def get_model_capabilities(self, model_type: ModelType) -> ModelCapabilities:
        """Get the capabilities of a specific model"""
        capabilities = ModelCapabilities()
        
        if model_type in [ModelType.QWEN_25_VL, ModelType.QWEN_OMNI]:
            capabilities.vision = True
            
        if model_type in [ModelType.MISTRAL_7B, ModelType.GEMMA_7B]:
            capabilities.code_generation = True
            
        if model_type in [ModelType.QWEN_3, ModelType.QWEN_OMNI]:
            capabilities.multilingual = True
            
        capabilities.max_tokens = self.model_configs[model_type].max_tokens
        return capabilities

    async def generate_text(
        self,
        prompt: str,
        model_type: ModelType,
        max_tokens: Optional[int] = None,
        temperature: float = 0.7,
        system_prompt: Optional[str] = None
    ) -> ModelResponse:
        """Generate text using specified model"""
        if model_type not in self.loaded_models:
            await self.load_model(model_type)
            
        model, tokenizer = self.loaded_models[model_type]
        config = self.model_configs[model_type]
        
        # Prepare prompt with system message if provided
        full_prompt = f"{system_prompt or config.system_prompt}\n\n{prompt}" if system_prompt else prompt
        
        # Tokenize input
        inputs = tokenizer(
            full_prompt,
            return_tensors="pt",
            max_length=config.context_window,
            truncation=True
        ).to(self.device)
        
        # Generate
        outputs = model.generate(
            **inputs,
            max_new_tokens=max_tokens or config.max_tokens,
            temperature=temperature,
            do_sample=True
        )
        
        # Decode output
        generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        return ModelResponse(
            text=generated_text.replace(full_prompt, "").strip(),
            tokens_used=len(outputs[0]),
            model_name=model_type.value
        )

    async def get_best_model_for_task(
        self,
        task: str,
        required_capabilities: List[str],
        gpu_available: bool
    ) -> ModelType:
        """Get the most suitable model for a given task"""
        suitable_models = []
        
        for model_type in ModelType:
            config = self.model_configs.get(model_type)
            if not config:
                continue
                
            # Check GPU requirement
            if config.requires_gpu and not gpu_available:
                continue
                
            # Check capabilities
            capabilities = await self.get_model_capabilities(model_type)
            has_required_capabilities = all(
                hasattr(capabilities, cap) and getattr(capabilities, cap)
                for cap in required_capabilities
            )
            
            if has_required_capabilities:
                suitable_models.append(model_type)
        
        if not suitable_models:
            # Fallback to GPT-3.5 if no suitable model found
            return ModelType.GPT35
            
        # Return the model with largest context window
        return max(
            suitable_models,
            key=lambda m: self.model_configs[m].context_window
        )

    async def chat(
        self,
        messages: List[Dict[str, str]],
        model_type: ModelType,
        temperature: float = 0.7
    ) -> ModelResponse:
        """Chat with the model"""
        # Convert chat messages to prompt format
        prompt = "\n".join([
            f"{msg['role'].title()}: {msg['content']}"
            for msg in messages
        ])
        
        return await self.generate_text(
            prompt=prompt,
            model_type=model_type,
            temperature=temperature
        )
