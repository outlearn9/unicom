from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ...dependencies import get_current_user
from ....core.ai.service import AIService, AIRequest, AIResponse
from ....core.ai.video_ai import VideoAIService, MeetingInsights
from ....core.ai.communication_ai import CommunicationAIService, EmailSuggestion
from ....core.ai.llm_manager import (
    LLMManager,
    ModelProvider,
    ModelType,
    ModelResponse
)
from ....core.ai.model_config import OpenRouterConfig, GroqConfig
import os

router = APIRouter()

# Initialize AI services with OpenRouter and Groq
llm_manager = LLMManager(
    openrouter_config=OpenRouterConfig(
        api_key=os.getenv("OPENROUTER_API_KEY", "")
    ),
    groq_config=GroqConfig(
        api_key=os.getenv("GROQ_API_KEY", "")
    )
)
ai_service = AIService(llm_manager=llm_manager)
video_ai = VideoAIService(ai_service)
communication_ai = CommunicationAIService(ai_service)


class TranscriptAnalysisRequest(BaseModel):
    """Request model for transcript analysis"""
    transcript: str
    meeting_id: Optional[str] = None


class MessageImprovementRequest(BaseModel):
    """Request model for message improvement"""
    message: str
    context: Optional[Dict[str, Any]] = None


class GenerateRequest(BaseModel):
    """Request model for text generation"""
    prompt: str
    provider: Optional[ModelProvider] = ModelProvider.OPENROUTER
    model: Optional[str] = None
    temperature: Optional[float] = 0.7
    max_tokens: Optional[int] = 1000


class EmailResponseRequest(BaseModel):
    """Request model for message improvement"""
    message: str
    context: Optional[Dict[str, Any]] = None


@router.post("/meeting/analyze", response_model=MeetingInsights)
async def analyze_meeting(
    request: TranscriptAnalysisRequest,
    current_user: Dict = Depends(get_current_user)
):
    """Analyze meeting transcript and generate insights"""
    try:
        return await video_ai.analyze_meeting_transcript(request.transcript)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/meeting/improve")
async def suggest_meeting_improvements(
    request: TranscriptAnalysisRequest,
    current_user: Dict = Depends(get_current_user)
) -> List[str]:
    """Get suggestions for improving meeting effectiveness"""
    try:
        return await video_ai.suggest_meeting_improvements(request.transcript)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate", response_model=ModelResponse)
async def generate_text(
    request: GenerateRequest,
    current_user: dict = Depends(get_current_user)
):
    """Generate text using configured AI providers (OpenRouter/Groq)"""
    try:
        return await llm_manager.generate_with_fallback(
            prompt=request.prompt,
            preferred_provider=request.provider,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/providers")
async def list_providers(current_user: dict = Depends(get_current_user)):
    """List available AI providers and their models"""
    providers = {
        ModelProvider.OPENROUTER: [
            model.value for model in ModelType 
            if model.value.startswith(("anthropic/", "openai/", "mistralai/", "upstage/"))
        ],
        ModelProvider.GROQ: [
            model.value for model in ModelType
            if model.value in ["mixtral-8x7b-32768", "llama2-70b-4096", "gemma-7b-it"]
        ],
        ModelProvider.LOCAL: [
            model.value for model in ModelType
            if model.value.startswith(("llama-", "google/", "mistralai/Mistral"))
        ]
    }
    return providers


@router.post("/email/generate", response_model=EmailSuggestion)
async def generate_email_response(
    request: EmailResponseRequest,
    current_user: Dict = Depends(get_current_user)
):
    """Generate an AI-powered email response"""
    try:
        return await communication_ai.generate_email_response(
            request.original_email,
            request.context
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/message/improve")
async def improve_message(
    request: MessageImprovementRequest,
    current_user: Dict = Depends(get_current_user)
) -> str:
    """Improve message clarity and professionalism"""
    try:
        return await communication_ai.improve_message_clarity(request.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/message/response-time")
async def get_response_time(
    request: MessageImprovementRequest,
    current_user: Dict = Depends(get_current_user)
) -> str:
    """Get suggested response time based on message urgency"""
    try:
        return await communication_ai.suggest_response_time(request.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
