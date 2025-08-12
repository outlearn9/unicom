from typing import List, Dict, Any, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from ...dependencies import get_current_user
from ....core.ai.assistant import (
    UniversalAssistant,
    AssistantRequest,
    AssistantMode,
    TaskItem,
    DailySummary
)
from ....core.ai.query_engine import (
    SmartQueryEngine,
    GeneralQuery,
    QueryContext,
    QueryResponse
)

router = APIRouter()

# Initialize AI Assistant and Query Engine
assistant = UniversalAssistant(openai_api_key="your-api-key")  # TODO: Get from config
query_engine = SmartQueryEngine(
    openai_api_key="your-api-key",  # TODO: Get from config
    weather_api_key="your-weather-api-key",  # TODO: Get from config
    news_api_key="your-news-api-key",  # TODO: Get from config
    finance_api_key="your-finance-api-key"  # TODO: Get from config
)


class SummaryRequest(BaseModel):
    """Request for summarization"""
    content: str
    context: Optional[Dict[str, Any]] = None


class AnalysisRequest(BaseModel):
    """Request for analysis"""
    content: str
    context: Optional[Dict[str, Any]] = None


@router.post("/summarize")
async def summarize_content(
    request: SummaryRequest,
    current_user: Dict = Depends(get_current_user)
) -> str:
    """Summarize any content"""
    try:
        assistant_request = AssistantRequest(
            mode=AssistantMode.SUMMARIZE,
            content=request.content,
            context=request.context,
            user_id=current_user["id"]
        )
        return await assistant.process_request(assistant_request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze")
async def analyze_content(
    request: AnalysisRequest,
    current_user: Dict = Depends(get_current_user)
) -> Dict[str, Any]:
    """Analyze content and extract insights"""
    try:
        assistant_request = AssistantRequest(
            mode=AssistantMode.ANALYZE,
            content=request.content,
            context=request.context,
            user_id=current_user["id"]
        )
        return await assistant.process_request(assistant_request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/organize")
async def organize_tasks(
    request: AnalysisRequest,
    current_user: Dict = Depends(get_current_user)
) -> Dict[str, List[TaskItem]]:
    """Organize tasks into personal and professional categories"""
    try:
        assistant_request = AssistantRequest(
            mode=AssistantMode.ORGANIZE,
            content=request.content,
            context=request.context,
            user_id=current_user["id"]
        )
        return await assistant.process_request(assistant_request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/daily-summary")
async def get_daily_summary(
    date: datetime = Query(default=None),
    current_user: Dict = Depends(get_current_user)
) -> DailySummary:
    """Get a summary of the day's activities and tasks"""
    try:
        return await assistant.get_daily_summary(
            user_id=current_user["id"],
            date=date or datetime.now()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/plan")
async def create_plan(
    request: AnalysisRequest,
    current_user: Dict = Depends(get_current_user)
) -> List[TaskItem]:
    """Create a structured plan from tasks"""
    try:
        assistant_request = AssistantRequest(
            mode=AssistantMode.PLAN,
            content=request.content,
            context=request.context,
            user_id=current_user["id"]
        )
        return await assistant.process_request(assistant_request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/assist")
async def get_assistance(
    request: SummaryRequest,
    current_user: Dict = Depends(get_current_user)
) -> str:
    """Get general AI assistance"""
    try:
        assistant_request = AssistantRequest(
            mode=AssistantMode.ASSIST,
            content=request.content,
            context=request.context,
            user_id=current_user["id"]
        )
        return await assistant.process_request(assistant_request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/query", response_model=QueryResponse)
async def general_query(
    query: GeneralQuery,
    current_user: Dict = Depends(get_current_user)
) -> QueryResponse:
    """Handle any general query (weather, travel, calendar, finance, news, etc.)"""
    try:
        # Add user's context if available
        if not query.context:
            query.context = QueryContext()
        
        # Add user's location if available
        if not query.context.user_location:
            query.context.user_location = current_user.get("location")
        
        # Add user's calendar data if needed
        if "calendar" in query.query.lower() or "schedule" in query.query.lower():
            # TODO: Fetch user's calendar data
            query.context.calendar_data = {}
        
        return await query_engine.process_query(query)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
