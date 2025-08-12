from typing import Dict, Any, Optional, List
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from ...dependencies import get_current_user
from ....core.browser.headless import HeadlessBrowserManager, BrowserAction

router = APIRouter()
browser_manager = HeadlessBrowserManager()

class BrowserSessionResponse(BaseModel):
    """Response model for browser session creation"""
    session_id: str
    message: str = "Session created successfully"

class BrowserActionsRequest(BaseModel):
    """Request model for executing browser actions"""
    actions: List[BrowserAction]
    context: Optional[Dict[str, Any]] = Field(default_factory=dict)

@router.post("/session", response_model=BrowserSessionResponse)
async def create_browser_session(
    context: Optional[Dict[str, Any]] = None,
    current_user: Dict = Depends(get_current_user)
):
    """Create a new browser session"""
    try:
        session_context = context or {}
        session_context["user_id"] = current_user["id"]
        
        session_id = await browser_manager.create_session(session_context)
        return BrowserSessionResponse(session_id=session_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/session/{session_id}/execute")
async def execute_browser_actions(
    session_id: str,
    request: BrowserActionsRequest,
    current_user: Dict = Depends(get_current_user)
):
    """Execute browser actions in a session"""
    try:
        results = await browser_manager.execute_actions(session_id, request.actions)
        return {"results": results}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/session/{session_id}")
async def close_browser_session(
    session_id: str,
    current_user: Dict = Depends(get_current_user)
):
    """Close a browser session"""
    try:
        await browser_manager.close_session(session_id)
        return {"message": f"Session {session_id} closed successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/cleanup")
async def cleanup_sessions(
    max_age_minutes: int = 30,
    current_user: Dict = Depends(get_current_user)
):
    """Cleanup old browser sessions"""
    try:
        await browser_manager.cleanup_old_sessions(max_age_minutes)
        return {"message": "Old sessions cleaned up successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
