"""Configuration for different AI providers"""
from pydantic import BaseModel
from typing import Optional


class OpenRouterConfig(BaseModel):
    """OpenRouter configuration"""
    api_key: str
    org_key: Optional[str] = None
    default_model: str = "anthropic/claude-3-opus"
    api_base: str = "https://openrouter.ai/api/v1"


class GroqConfig(BaseModel):
    """Groq configuration"""
    api_key: str
    default_model: str = "mixtral-8x7b-32768"
    api_base: str = "https://api.groq.com/v1"
