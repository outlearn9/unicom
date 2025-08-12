from typing import Dict, List, Any, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ....core.ai.personalization import (
    PersonalizationEngine,
    PersonalizationContext,
    TimeOfDay
)
from ...dependencies import get_current_user
from ....core.ai.user_behavior import PersonaManager

router = APIRouter()
persona_manager = PersonaManager()
personalization = PersonalizationEngine(persona_manager)


class AIStyleRequest(BaseModel):
    """Request for AI response style"""
    context: PersonalizationContext
    query_type: Optional[str] = None


class WorkflowRequest(BaseModel):
    """Request for workflow suggestions"""
    context: PersonalizationContext


class ModelSelectionRequest(BaseModel):
    """Request for AI model selection"""
    task_type: str
    context: Dict[str, Any]


@router.get("/ai/style")
async def get_ai_style(
    request: AIStyleRequest,
    current_user: Dict = Depends(get_current_user)
):
    """Get personalized AI response style"""
    try:
        return await personalization.get_ai_response_style(
            user_id=current_user["id"],
            context=request.context,
            query_type=request.query_type
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/interface")
async def get_interface_preferences(
    context: PersonalizationContext,
    current_user: Dict = Depends(get_current_user)
):
    """Get personalized interface settings"""
    try:
        return await personalization.get_interface_preferences(
            user_id=current_user["id"],
            context=context
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/workflow/suggestions")
async def get_workflow_suggestions(
    request: WorkflowRequest,
    current_user: Dict = Depends(get_current_user)
):
    """Get personalized workflow suggestions"""
    try:
        return await personalization.get_workflow_suggestions(
            user_id=current_user["id"],
            context=request.context
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ai/model")
async def get_model_selection(
    request: ModelSelectionRequest,
    current_user: Dict = Depends(get_current_user)
):
    """Get personalized AI model selection"""
    try:
        return await personalization.get_ai_model_selection(
            user_id=current_user["id"],
            task_type=request.task_type,
            context=request.context
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/contexts")
async def get_available_contexts():
    """Get all available personalization contexts"""
    return {
        "contexts": [context.value for context in PersonalizationContext],
        "time_periods": [period.value for period in TimeOfDay]
    }
