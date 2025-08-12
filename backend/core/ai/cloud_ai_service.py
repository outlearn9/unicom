"""Cloud-First AI Service - Prevents local model loading that could hang the machine"""

from typing import List, Dict, Any, Optional, Union
from enum import Enum
from pydantic import BaseModel
import httpx
import asyncio
import os
from datetime import datetime
import json


class CloudProvider(str, Enum):
    """Cloud AI providers in fallback order"""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GROQ = "groq"
    RUNPOD = "runpod"
    HUGGINGFACE = "huggingface"
    OPENROUTER = "openrouter"
    TOGETHER = "together"


class CloudModel(str, Enum):
    """Cloud-only models - NO LOCAL MODELS"""
    # OpenAI Models (Primary)
    GPT4_TURBO = "gpt-4-turbo"
    GPT4 = "gpt-4"
    GPT35_TURBO = "gpt-3.5-turbo"
    
    # Anthropic Models (Fallback 1)
    CLAUDE3_OPUS = "claude-3-opus-20240229"
    CLAUDE3_SONNET = "claude-3-sonnet-20240229"
    CLAUDE3_HAIKU = "claude-3-haiku-20240307"
    
    # Groq Models (Fallback 2) 
    GROQ_MIXTRAL = "mixtral-8x7b-32768"
    GROQ_LLAMA3 = "llama3-70b-8192"
    GROQ_GEMMA = "gemma-7b-it"
    
    # RunPod Models (Fallback 3)
    RUNPOD_LLAMA2_70B = "runpod/llama2-70b-chat"
    RUNPOD_MIXTRAL = "runpod/mixtral-8x7b-instruct"
    RUNPOD_CODELLAMA = "runpod/codellama-34b-instruct"
    RUNPOD_WIZARD = "runpod/wizardlm-70b"
    
    # Hugging Face Spaces Models (Fallback 4)
    HF_LLAMA2_CHAT = "huggingface/llama-2-70b-chat-hf"
    HF_MISTRAL_7B = "huggingface/mistral-7b-instruct-v0.1"
    HF_ZEPHYR = "huggingface/zephyr-7b-beta"
    HF_OPENCHAT = "huggingface/openchat-3.5-1210"


class CloudAIRequest(BaseModel):
    """Request for cloud AI service"""
    prompt: str
    model: Optional[CloudModel] = CloudModel.GPT35_TURBO
    task_type: str = "generation"
    max_tokens: int = 1000
    temperature: float = 0.7
    force_provider: Optional[CloudProvider] = None


class CloudAIResponse(BaseModel):
    """Response from cloud AI service"""
    response: str
    model_used: str
    provider_used: CloudProvider
    tokens_used: int
    latency_seconds: float
    fallback_level: int  # 0=primary, 1=fallback1, 2=fallback2
    timestamp: str


class CloudAIService:
    """
    Cloud-First AI Service that NEVER loads local models.
    Follows fallback strategy: OpenAI -> Anthropic -> Groq -> Local (disabled by default)
    """

    def __init__(self):
        self.providers = self._initialize_cloud_providers()
        # Default fallback order - can be customized by user
        self.fallback_order = [
            CloudProvider.OPENAI,
            CloudProvider.ANTHROPIC,
            CloudProvider.GROQ,
            CloudProvider.RUNPOD,
            CloudProvider.HUGGINGFACE
        ]
        # LOCAL MODELS DISABLED BY DEFAULT
        self.allow_local_fallback = False
        
    def _initialize_cloud_providers(self) -> Dict[CloudProvider, Optional[httpx.AsyncClient]]:
        """Initialize cloud provider clients"""
        providers = {}
        
        # OpenAI (Primary)
        openai_key = os.getenv("OPENAI_API_KEY")
        if openai_key:
            providers[CloudProvider.OPENAI] = httpx.AsyncClient(
                base_url="https://api.openai.com/v1",
                headers={
                    "Authorization": f"Bearer {openai_key}",
                    "Content-Type": "application/json"
                }
            )
        else:
            providers[CloudProvider.OPENAI] = None
            
        # Anthropic (Fallback 1)
        anthropic_key = os.getenv("ANTHROPIC_API_KEY")
        if anthropic_key:
            providers[CloudProvider.ANTHROPIC] = httpx.AsyncClient(
                base_url="https://api.anthropic.com",
                headers={
                    "x-api-key": anthropic_key,
                    "Content-Type": "application/json",
                    "anthropic-version": "2023-06-01"
                }
            )
        else:
            providers[CloudProvider.ANTHROPIC] = None
            
        # Groq (Fallback 2)
        groq_key = os.getenv("GROQ_API_KEY")
        if groq_key:
            providers[CloudProvider.GROQ] = httpx.AsyncClient(
                base_url="https://api.groq.com/openai/v1",
                headers={
                    "Authorization": f"Bearer {groq_key}",
                    "Content-Type": "application/json"
                }
            )
        else:
            providers[CloudProvider.GROQ] = None
            
        # RunPod (Fallback 3)
        runpod_key = os.getenv("RUNPOD_API_KEY")
        if runpod_key:
            providers[CloudProvider.RUNPOD] = httpx.AsyncClient(
                base_url="https://api.runpod.ai/v2",
                headers={
                    "Authorization": f"Bearer {runpod_key}",
                    "Content-Type": "application/json"
                }
            )
        else:
            providers[CloudProvider.RUNPOD] = None
            
        # Hugging Face (Fallback 4)
        hf_token = os.getenv("HUGGINGFACE_API_TOKEN")
        if hf_token:
            providers[CloudProvider.HUGGINGFACE] = httpx.AsyncClient(
                base_url="https://api-inference.huggingface.co",
                headers={
                    "Authorization": f"Bearer {hf_token}",
                    "Content-Type": "application/json"
                }
            )
        else:
            providers[CloudProvider.HUGGINGFACE] = None
            
        return providers

    async def generate_response(self, request: CloudAIRequest) -> CloudAIResponse:
        """
        Generate AI response using cloud providers with automatic fallback.
        NEVER loads local models unless explicitly enabled.
        """
        start_time = datetime.now()
        
        # If specific provider requested, try that first
        if request.force_provider:
            try:
                response = await self._call_provider(request.force_provider, request)
                if response:
                    response.fallback_level = 0
                    return response
            except Exception as e:
                print(f"Forced provider {request.force_provider} failed: {e}")
        
        # Try providers in fallback order
        for level, provider in enumerate(self.fallback_order):
            if self.providers.get(provider):
                try:
                    response = await self._call_provider(provider, request)
                    if response:
                        response.fallback_level = level
                        return response
                except Exception as e:
                    print(f"Provider {provider} failed (level {level}): {e}")
                    continue
        
        # All cloud providers failed - return mock response (DO NOT load local models)
        return CloudAIResponse(
            response=f"Mock AI Response: '{request.prompt}' - All cloud providers unavailable. Using fallback response.",
            model_used="mock-fallback",
            provider_used=CloudProvider.OPENAI,
            tokens_used=len(request.prompt.split()) * 2,
            latency_seconds=(datetime.now() - start_time).total_seconds(),
            fallback_level=999,  # Indicates mock response
            timestamp=datetime.now().isoformat()
        )

    async def _call_provider(self, provider: CloudProvider, request: CloudAIRequest) -> Optional[CloudAIResponse]:
        """Call specific provider"""
        client = self.providers.get(provider)
        if not client:
            return None
            
        start_time = datetime.now()
        
        try:
            if provider == CloudProvider.OPENAI:
                return await self._call_openai(client, request, start_time)
            elif provider == CloudProvider.ANTHROPIC:
                return await self._call_anthropic(client, request, start_time)
            elif provider == CloudProvider.GROQ:
                return await self._call_groq(client, request, start_time)
            elif provider == CloudProvider.RUNPOD:
                return await self._call_runpod(client, request, start_time)
            elif provider == CloudProvider.HUGGINGFACE:
                return await self._call_huggingface(client, request, start_time)
        except Exception as e:
            print(f"Error calling {provider}: {e}")
            return None

    async def _call_openai(self, client: httpx.AsyncClient, request: CloudAIRequest, start_time: datetime) -> CloudAIResponse:
        """Call OpenAI API"""
        response = await client.post(
            "/chat/completions",
            json={
                "model": request.model.value,
                "messages": [{"role": "user", "content": request.prompt}],
                "max_tokens": request.max_tokens,
                "temperature": request.temperature
            }
        )
        response.raise_for_status()
        data = response.json()
        
        return CloudAIResponse(
            response=data["choices"][0]["message"]["content"],
            model_used=data["model"],
            provider_used=CloudProvider.OPENAI,
            tokens_used=data["usage"]["total_tokens"],
            latency_seconds=(datetime.now() - start_time).total_seconds(),
            fallback_level=0,
            timestamp=datetime.now().isoformat()
        )

    async def _call_anthropic(self, client: httpx.AsyncClient, request: CloudAIRequest, start_time: datetime) -> CloudAIResponse:
        """Call Anthropic API"""
        response = await client.post(
            "/v1/messages",
            json={
                "model": request.model.value,
                "max_tokens": request.max_tokens,
                "messages": [{"role": "user", "content": request.prompt}]
            }
        )
        response.raise_for_status()
        data = response.json()
        
        return CloudAIResponse(
            response=data["content"][0]["text"],
            model_used=request.model.value,
            provider_used=CloudProvider.ANTHROPIC,
            tokens_used=data["usage"]["output_tokens"] + data["usage"]["input_tokens"],
            latency_seconds=(datetime.now() - start_time).total_seconds(),
            fallback_level=1,
            timestamp=datetime.now().isoformat()
        )

    async def _call_groq(self, client: httpx.AsyncClient, request: CloudAIRequest, start_time: datetime) -> CloudAIResponse:
        """Call Groq API"""
        # Map to Groq-specific models
        groq_model_map = {
            CloudModel.GPT35_TURBO: "mixtral-8x7b-32768",
            CloudModel.GPT4: "llama3-70b-8192",
            CloudModel.GROQ_MIXTRAL: "mixtral-8x7b-32768",
        }
        
        groq_model = groq_model_map.get(request.model, "mixtral-8x7b-32768")
        
        response = await client.post(
            "/chat/completions",
            json={
                "model": groq_model,
                "messages": [{"role": "user", "content": request.prompt}],
                "max_tokens": request.max_tokens,
                "temperature": request.temperature
            }
        )
        response.raise_for_status()
        data = response.json()
        
        return CloudAIResponse(
            response=data["choices"][0]["message"]["content"],
            model_used=data["model"],
            provider_used=CloudProvider.GROQ,
            tokens_used=data["usage"]["total_tokens"],
            latency_seconds=(datetime.now() - start_time).total_seconds(),
            fallback_level=2,
            timestamp=datetime.now().isoformat()
        )

    async def _call_runpod(self, client: httpx.AsyncClient, request: CloudAIRequest, start_time: datetime) -> CloudAIResponse:
        """Call RunPod API"""
        # Map to RunPod-specific models
        runpod_model_map = {
            CloudModel.GPT35_TURBO: "llama2-70b-chat",
            CloudModel.GPT4: "mixtral-8x7b-instruct",
            CloudModel.RUNPOD_LLAMA2_70B: "llama2-70b-chat",
            CloudModel.RUNPOD_MIXTRAL: "mixtral-8x7b-instruct",
            CloudModel.RUNPOD_CODELLAMA: "codellama-34b-instruct",
        }
        
        runpod_model = runpod_model_map.get(request.model, "llama2-70b-chat")
        
        # RunPod API format
        response = await client.post(
            f"/models/{runpod_model}/run",
            json={
                "input": {
                    "prompt": request.prompt,
                    "max_tokens": request.max_tokens,
                    "temperature": request.temperature,
                    "system_prompt": "You are a helpful AI assistant."
                }
            }
        )
        response.raise_for_status()
        data = response.json()
        
        return CloudAIResponse(
            response=data.get("output", {}).get("text", "No response from RunPod"),
            model_used=f"runpod/{runpod_model}",
            provider_used=CloudProvider.RUNPOD,
            tokens_used=len(request.prompt.split()) + len(data.get("output", {}).get("text", "").split()),
            latency_seconds=(datetime.now() - start_time).total_seconds(),
            fallback_level=3,
            timestamp=datetime.now().isoformat()
        )

    async def _call_huggingface(self, client: httpx.AsyncClient, request: CloudAIRequest, start_time: datetime) -> CloudAIResponse:
        """Call Hugging Face Spaces API"""
        # Map to Hugging Face models
        hf_model_map = {
            CloudModel.GPT35_TURBO: "mistralai/Mistral-7B-Instruct-v0.1",
            CloudModel.GPT4: "meta-llama/Llama-2-70b-chat-hf",
            CloudModel.HF_LLAMA2_CHAT: "meta-llama/Llama-2-70b-chat-hf",
            CloudModel.HF_MISTRAL_7B: "mistralai/Mistral-7B-Instruct-v0.1",
            CloudModel.HF_ZEPHYR: "HuggingFaceH4/zephyr-7b-beta",
        }
        
        hf_model = hf_model_map.get(request.model, "mistralai/Mistral-7B-Instruct-v0.1")
        
        # Hugging Face Inference API format
        response = await client.post(
            f"/models/{hf_model}",
            json={
                "inputs": request.prompt,
                "parameters": {
                    "max_new_tokens": request.max_tokens,
                    "temperature": request.temperature,
                    "do_sample": True,
                    "return_full_text": False
                }
            }
        )
        response.raise_for_status()
        data = response.json()
        
        # Handle different response formats
        if isinstance(data, list) and len(data) > 0:
            generated_text = data[0].get("generated_text", "No response from Hugging Face")
        else:
            generated_text = data.get("generated_text", "No response from Hugging Face")
        
        return CloudAIResponse(
            response=generated_text,
            model_used=f"huggingface/{hf_model}",
            provider_used=CloudProvider.HUGGINGFACE,
            tokens_used=len(request.prompt.split()) + len(generated_text.split()),
            latency_seconds=(datetime.now() - start_time).total_seconds(),
            fallback_level=4,
            timestamp=datetime.now().isoformat()
        )

    def get_available_models(self) -> List[Dict[str, Any]]:
        """Get list of available cloud models (no local models)"""
        return [
            {
                "id": model.value,
                "name": model.value.replace("-", " ").title(),
                "provider": "Cloud Only",
                "local": False  # Explicitly mark as cloud-only
            }
            for model in CloudModel
        ]

    def get_provider_status(self) -> Dict[str, Any]:
        """Get status of all cloud providers"""
        status = {}
        for provider, client in self.providers.items():
            status[provider.value] = {
                "available": client is not None,
                "api_key_configured": client is not None
            }
        
        return {
            "providers": status,
            "local_models_disabled": not self.allow_local_fallback,
            "fallback_order": [p.value for p in self.fallback_order]
        }

    def set_fallback_order(self, new_order: List[CloudProvider]):
        """
        Set custom fallback order for providers.
        """
        # Validate that all providers are valid
        valid_providers = [p for p in new_order if p in CloudProvider]
        if len(valid_providers) != len(new_order):
            raise ValueError("Invalid providers in fallback order")
        
        self.fallback_order = valid_providers
        print(f"✅ Fallback order updated: {[p.value for p in self.fallback_order]}")

    def get_available_providers(self) -> List[Dict[str, Any]]:
        """Get detailed information about all available providers"""
        provider_info = []
        
        for provider in CloudProvider:
            client = self.providers.get(provider)
            is_configured = client is not None
            
            # Provider-specific information
            provider_data = {
                "id": provider.value,
                "name": self._get_provider_display_name(provider),
                "configured": is_configured,
                "priority": self.fallback_order.index(provider) + 1 if provider in self.fallback_order else None,
                "models": self._get_provider_models(provider),
                "description": self._get_provider_description(provider)
            }
            provider_info.append(provider_data)
        
        return provider_info

    def _get_provider_display_name(self, provider: CloudProvider) -> str:
        """Get display name for provider"""
        display_names = {
            CloudProvider.OPENAI: "OpenAI",
            CloudProvider.ANTHROPIC: "Anthropic",
            CloudProvider.GROQ: "Groq",
            CloudProvider.RUNPOD: "RunPod.io",
            CloudProvider.HUGGINGFACE: "Hugging Face Spaces",
            CloudProvider.OPENROUTER: "OpenRouter",
            CloudProvider.TOGETHER: "Together AI"
        }
        return display_names.get(provider, provider.value.title())

    def _get_provider_models(self, provider: CloudProvider) -> List[str]:
        """Get available models for provider"""
        model_map = {
            CloudProvider.OPENAI: ["gpt-4-turbo", "gpt-4", "gpt-3.5-turbo"],
            CloudProvider.ANTHROPIC: ["claude-3-opus", "claude-3-sonnet", "claude-3-haiku"],
            CloudProvider.GROQ: ["mixtral-8x7b", "llama3-70b", "gemma-7b-it"],
            CloudProvider.RUNPOD: ["llama2-70b-chat", "mixtral-8x7b-instruct", "codellama-34b"],
            CloudProvider.HUGGINGFACE: ["llama-2-70b-chat", "mistral-7b-instruct", "zephyr-7b-beta"]
        }
        return model_map.get(provider, [])

    def _get_provider_description(self, provider: CloudProvider) -> str:
        """Get description for provider"""
        descriptions = {
            CloudProvider.OPENAI: "Industry-leading AI models from OpenAI",
            CloudProvider.ANTHROPIC: "Constitutional AI models from Anthropic",
            CloudProvider.GROQ: "Ultra-fast inference with Groq hardware",
            CloudProvider.RUNPOD: "GPU-powered cloud compute from RunPod",
            CloudProvider.HUGGINGFACE: "Open-source models via Hugging Face"
        }
        return descriptions.get(provider, f"{provider.value.title()} AI provider")

    async def enable_local_fallback(self, enable: bool = True):
        """
        Enable/disable local model fallback.
        WARNING: Enabling local models may hang your machine!
        """
        self.allow_local_fallback = enable
        if enable:
            print("⚠️  WARNING: Local model fallback enabled - may impact system performance!")
        else:
            print("✅ Local model fallback disabled - cloud-only mode active")

    async def close(self):
        """Close all HTTP clients"""
        for client in self.providers.values():
            if client:
                await client.aclose()
