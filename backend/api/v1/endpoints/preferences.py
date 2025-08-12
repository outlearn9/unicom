from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from ...dependencies import get_current_user
from ....core.integrations.video.service_config import (
    UserServicePreferences,
    TranscriptionService,
    TranslationService,
    SummarizationService,
    KeywordExtractionService
)
from ....core.ai.user_behavior import (
    PersonaManager,
    UserPreferences,
    UserPersona,
    InteractionType
)

router = APIRouter()
persona_manager = PersonaManager()


class InteractionRequest(BaseModel):
    """Request model for tracking interactions"""
    interaction_type: InteractionType
    feature: str
    context: Dict[str, Any]
    duration: Optional[float] = None
    success: Optional[bool] = None


@router.get("/preferences", response_model=Dict[str, Any])
async def get_user_preferences(current_user: Dict = Depends(get_current_user)):
    """Get user's combined service and persona preferences"""
    # Get service preferences
    service_prefs = UserServicePreferences()  # TODO: Fetch from database
    
    # Get persona preferences
    persona = persona_manager.get_persona(current_user["id"])
    if not persona:
        persona = UserPersona(
            user_id=current_user["id"],
            preferences=UserPreferences()
        )
    
    return {
        "service": service_prefs.dict(),
        "persona": persona.dict()
    }


@router.put("/preferences/service", response_model=UserServicePreferences)
async def update_service_preferences(
    preferences: UserServicePreferences,
    current_user: Dict = Depends(get_current_user)
):
    """Update user's service preferences"""
    # TODO: Save to database
    return preferences


@router.put("/preferences/persona", response_model=UserPersona)
async def update_persona_preferences(
    preferences: UserPreferences,
    current_user: Dict = Depends(get_current_user)
):
    """Update user's persona preferences"""
    return await persona_manager.update_preferences(current_user["id"], preferences)


@router.post("/track")
async def track_interaction(
    request: InteractionRequest,
    current_user: Dict = Depends(get_current_user)
):
    """Track a user interaction for behavior analysis"""
    await persona_manager.track_interaction(
        user_id=current_user["id"],
        interaction_type=request.interaction_type,
        feature=request.feature,
        context=request.context,
        duration=request.duration,
        success=request.success
    )
    return {"status": "success"}


@router.get("/available-services")
async def get_available_services():
    """Get all available services for each category"""
    return {
        "transcription": [service.value for service in TranscriptionService],
        "translation": [service.value for service in TranslationService],
        "summarization": [service.value for service in SummarizationService],
        "keyword_extraction": [service.value for service in KeywordExtractionService],
        "agents": {
            "templates": await agent_builder.get_templates(),
            "capabilities": agent_builder.get_capabilities(),
            "integrations": service_registry.mcp_manager.get_providers()
        }
    }
