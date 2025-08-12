from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from ...dependencies import get_current_user
from ....browser_service import browser_manager

router = APIRouter()

class WebpageInfo(BaseModel):
    """Model for webpage info extraction"""
    url: str
    selectors: Optional[Dict[str, str]] = None
    screenshot: bool = False
    wait_for: Optional[str] = None

class BrowserResult(BaseModel):
    """Model for browser automation results"""
    success: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

@router.post("/extract", response_model=BrowserResult)
async def extract_webpage_info(
    request: WebpageInfo,
    current_user: Dict = Depends(get_current_user)
):
    """
    Extract information from a webpage using headless browser.
    Example selectors:
    {
        "title": "h1.main-title",
        "price": ".product-price",
        "description": ".product-description"
    }
    """
    try:
        # Create a new browser session
        session_id = await browser_manager.create_session({"user_id": current_user["id"]})
        
        actions = []
        
        # Navigate to the URL
        actions.append({
            "action": "goto",
            "url": request.url,
            "timeout": 30000
        })
        
        # Wait for specific element if specified
        if request.wait_for:
            actions.append({
                "action": "wait_for_selector",
                "selector": request.wait_for,
                "timeout": 30000
            })
        
        # Extract information using selectors
        results = {}
        if request.selectors:
            for key, selector in request.selectors.items():
                actions.append({
                    "action": "get_text",
                    "selector": selector,
                    "timeout": 10000
                })
        
        # Take screenshot if requested
        if request.screenshot:
            actions.append({
                "action": "screenshot",
                "options": {
                    "full_page": True,
                    "return_base64": True
                }
            })
        
        # Execute all actions
        results = await browser_manager.execute_actions(session_id, [
            BrowserAction(**action) for action in actions
        ])
        
        # Clean up session
        await browser_manager.close_session(session_id)
        
        # Process results
        data = {}
        for i, result in enumerate(results):
            if not result["success"]:
                return BrowserResult(
                    success=False,
                    error=f"Action {i} failed: {result.get('error')}"
                )
            
            if "text" in result:
                current_selector = list(request.selectors.keys())[i-1] # -1 for goto action
                data[current_selector] = result["text"]
            elif "screenshot" in result:
                data["screenshot"] = result["screenshot"]
        
        return BrowserResult(
            success=True,
            data=data
        )
        
    except Exception as e:
        return BrowserResult(
            success=False,
            error=str(e)
        )

@router.post("/form", response_model=BrowserResult)
async def fill_form(
    url: str,
    form_data: Dict[str, Any],
    submit_selector: str,
    current_user: Dict = Depends(get_current_user)
):
    """
    Fill and submit a web form using headless browser.
    Example:
    {
        "url": "https://example.com/form",
        "form_data": {
            "#email": "user@example.com",
            "#password": "password123",
            "#name": "John Doe"
        },
        "submit_selector": "button[type=submit]"
    }
    """
    try:
        # Create new session
        session_id = await browser_manager.create_session({"user_id": current_user["id"]})
        
        actions = []
        
        # Navigate to form
        actions.append({
            "action": "goto",
            "url": url,
            "timeout": 30000
        })
        
        # Fill form fields
        for selector, value in form_data.items():
            actions.append({
                "action": "type",
                "selector": selector,
                "value": str(value),
                "timeout": 10000
            })
        
        # Submit form
        actions.append({
            "action": "click",
            "selector": submit_selector,
            "timeout": 10000
        })
        
        # Execute actions
        results = await browser_manager.execute_actions(session_id, [
            BrowserAction(**action) for action in actions
        ])
        
        # Clean up
        await browser_manager.close_session(session_id)
        
        # Check results
        for i, result in enumerate(results):
            if not result["success"]:
                return BrowserResult(
                    success=False,
                    error=f"Action {i} failed: {result.get('error')}"
                )
        
        return BrowserResult(
            success=True,
            data={"message": "Form submitted successfully"}
        )
        
    except Exception as e:
        return BrowserResult(
            success=False,
            error=str(e)
        )

@router.post("/monitor", response_model=BrowserResult)
async def monitor_webpage(
    url: str,
    check_selector: str,
    interval_seconds: int = 300,  # 5 minutes default
    current_user: Dict = Depends(get_current_user)
):
    """
    Monitor a webpage for changes in specific element.
    Useful for tracking price changes, availability, etc.
    """
    try:
        # Create new session
        session_id = await browser_manager.create_session({"user_id": current_user["id"]})
        
        actions = [
            {
                "action": "goto",
                "url": url,
                "timeout": 30000
            },
            {
                "action": "get_text",
                "selector": check_selector,
                "timeout": 10000
            }
        ]
        
        # Execute actions
        results = await browser_manager.execute_actions(session_id, [
            BrowserAction(**action) for action in actions
        ])
        
        # Clean up
        await browser_manager.close_session(session_id)
        
        if not all(r["success"] for r in results):
            return BrowserResult(
                success=False,
                error="Failed to monitor webpage"
            )
        
        return BrowserResult(
            success=True,
            data={
                "current_value": results[1]["text"],
                "timestamp": datetime.now().isoformat()
            }
        )
        
    except Exception as e:
        return BrowserResult(
            success=False,
            error=str(e)
        )
